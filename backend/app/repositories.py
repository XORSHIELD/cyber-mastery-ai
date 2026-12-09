"""Repository functions: every SQL statement lives here.

Portable-SQL rules (see app/database.py): ``?`` placeholders, ``RETURNING id``
for new ids, ``ON CONFLICT`` for upserts. No engine-specific SQL here.
"""
from __future__ import annotations

import secrets
import time

from .database import RATE_HITS_DDL, IntegrityError, jdumps, jloads, row_to_dict, rows_to_dicts, utcnow

# ---------------------------------------------------------------- users ---


def create_user(conn, email, password_hash, display_name="", level="beginner",
                career_path="", role="learner") -> dict | None:
  try:
    cur = conn.execute(
      """INSERT INTO users (email, password_hash, display_name, role, level,
                            career_path, created_at)
         VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id""",
      (email.lower(), password_hash, display_name, role, level, career_path, utcnow()),
    )
    new_id = cur.fetchone()["id"]
    conn.commit()
  except IntegrityError:
    return None
  return get_user_by_id(conn, new_id)


def get_user_by_email(conn, email) -> dict | None:
  return row_to_dict(conn.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone())


def get_user_by_id(conn, user_id) -> dict | None:
  return row_to_dict(conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())


def update_user(conn, user_id, **fields) -> dict | None:
  allowed = {"display_name", "level", "career_path", "xp", "streak_count",
             "streak_last_date", "last_login", "role", "password_hash"}
  sets = [(k, v) for k, v in fields.items() if k in allowed]
  if sets:
    conn.execute(
      f"UPDATE users SET {', '.join(f'{k} = ?' for k, _ in sets)} WHERE id = ?",
      [v for _, v in sets] + [user_id],
    )
    conn.commit()
  return get_user_by_id(conn, user_id)


def list_users(conn, limit=100) -> list[dict]:
  return rows_to_dicts(
    conn.execute("SELECT * FROM users ORDER BY id LIMIT ?", (limit,)).fetchall()
  )


def save_verification(conn, user_id, code_hash, expires_at) -> None:
  conn.execute("INSERT INTO email_verifications (user_id, code_hash, expires_at, attempts)"
               " VALUES (?, ?, ?, 0)"
               " ON CONFLICT(user_id) DO UPDATE SET code_hash = excluded.code_hash,"
               " expires_at = excluded.expires_at, attempts = 0",
               (user_id, code_hash, expires_at))
  conn.commit()


def get_verification(conn, user_id) -> dict | None:
  return row_to_dict(conn.execute("SELECT * FROM email_verifications WHERE user_id = ?",
                                  (user_id,)).fetchone())


def bump_verification_attempts(conn, user_id) -> int:
  conn.execute("UPDATE email_verifications SET attempts = attempts + 1 WHERE user_id = ?",
               (user_id,))
  conn.commit()
  row = get_verification(conn, user_id)
  return row["attempts"] if row else 0


def clear_verification(conn, user_id) -> None:
  conn.execute("DELETE FROM email_verifications WHERE user_id = ?", (user_id,))
  conn.commit()


def delete_user(conn, user_id) -> bool:
  """Erase an account: redact its audit details, then delete (children cascade)."""
  conn.execute("UPDATE audit SET detail = '[redacted]' WHERE user_id = ?", (user_id,))
  cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
  conn.commit()
  return cur.rowcount > 0


# --------------------------------------------------------------- topics ---


def upsert_topic(conn, slug, title, category, description="", ord=0, level="beginner") -> dict:
  conn.execute(
    """INSERT INTO topics (slug, title, category, description, ord, level)
       VALUES (?, ?, ?, ?, ?, ?)
       ON CONFLICT(slug) DO UPDATE SET title=excluded.title, category=excluded.category,
         description=excluded.description, ord=excluded.ord, level=excluded.level""",
    (slug, title, category, description, ord, level),
  )
  conn.commit()
  return get_topic_by_slug(conn, slug)


def get_topic_by_slug(conn, slug) -> dict | None:
  return row_to_dict(conn.execute("SELECT * FROM topics WHERE slug = ?", (slug,)).fetchone())


def list_topics(conn) -> list[dict]:
  return rows_to_dicts(conn.execute("SELECT * FROM topics ORDER BY ord, id").fetchall())


def topic_counts(conn) -> dict[int, dict]:
  out: dict[int, dict] = {}
  for row in conn.execute("SELECT topic_id, COUNT(*) c FROM lessons GROUP BY topic_id"):
    out.setdefault(row["topic_id"], {})["lessons"] = row["c"]
  for row in conn.execute("SELECT topic_id, COUNT(*) c FROM questions GROUP BY topic_id"):
    out.setdefault(row["topic_id"], {})["questions"] = row["c"]
  return out


# -------------------------------------------------------------- lessons ---


def add_lesson(conn, topic_id, title, ord, body_md, key_points, level="beginner") -> int:
  cur = conn.execute(
    "INSERT INTO lessons (topic_id, title, ord, body_md, key_points, level) VALUES (?, ?, ?, ?, ?, ?) RETURNING id",
    (topic_id, title, ord, body_md, jdumps(key_points), level),
  )
  new_id = cur.fetchone()["id"]
  conn.commit()
  return new_id


def list_lessons(conn, topic_id) -> list[dict]:
  rows = rows_to_dicts(
    conn.execute("SELECT * FROM lessons WHERE topic_id = ? ORDER BY ord, id", (topic_id,)).fetchall()
  )
  for r in rows:
    r["key_points"] = jloads(r["key_points"], [])
  return rows


def get_lesson(conn, lesson_id) -> dict | None:
  row = row_to_dict(conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone())
  if row:
    row["key_points"] = jloads(row["key_points"], [])
  return row


def update_lesson(conn, lesson_id, **fields) -> dict | None:
  allowed = {"title", "ord", "body_md", "key_points", "level"}
  sets = []
  for k, v in fields.items():
    if k in allowed:
      sets.append((k, jdumps(v) if k == "key_points" else v))
  if sets:
    conn.execute(
      f"UPDATE lessons SET {', '.join(f'{k} = ?' for k, _ in sets)} WHERE id = ?",
      [v for _, v in sets] + [lesson_id],
    )
    conn.commit()
  return get_lesson(conn, lesson_id)


def delete_lesson(conn, lesson_id) -> bool:
  cur = conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
  conn.commit()
  return cur.rowcount > 0


def topic_has_content(conn, topic_id) -> bool:
  for table in ("lessons", "questions"):
    row = conn.execute(f"SELECT 1 FROM {table} WHERE topic_id = ? LIMIT 1",
                       (topic_id,)).fetchone()
    if row:
      return True
  return False


def delete_topic(conn, slug) -> bool:
  cur = conn.execute("DELETE FROM topics WHERE slug = ?", (slug,))
  conn.commit()
  return cur.rowcount > 0


def delete_track(conn, slug) -> bool:
  cur = conn.execute("DELETE FROM tracks WHERE slug = ?", (slug,))
  conn.commit()
  return cur.rowcount > 0


def get_setting(conn, key: str, default: str = "") -> str:
  row = conn.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
  return row["value"] if row else default


def set_setting(conn, key: str, value: str) -> None:
  conn.execute("INSERT INTO app_settings (key, value) VALUES (?, ?)"
               " ON CONFLICT(key) DO UPDATE SET value = excluded.value",
               (key, value))
  conn.commit()


# ------------------------------------------------------------ questions ---


def add_question(conn, topic_id, qtype, difficulty, prompt, options, answer_key,
                 rubric=None, explanation="", interview_role="", source="seed",
                 validated=1) -> int:
  cur = conn.execute(
    """INSERT INTO questions (topic_id, qtype, difficulty, prompt, options, answer_key,
                              rubric, explanation, interview_role, source, validated)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id""",
    (topic_id, qtype, difficulty, prompt, jdumps(options), jdumps(answer_key),
     jdumps(rubric), explanation, interview_role, source, validated),
  )
  new_id = cur.fetchone()["id"]
  conn.commit()
  return new_id


def get_question(conn, qid) -> dict | None:
  row = row_to_dict(conn.execute("SELECT * FROM questions WHERE id = ?", (qid,)).fetchone())
  return _hydrate_question(row) if row else None


def _hydrate_question(row: dict) -> dict:
  row["options"] = jloads(row["options"])
  row["answer_key"] = jloads(row["answer_key"], {})
  row["rubric"] = jloads(row["rubric"])
  return row


def query_questions(conn, topic_ids=None, difficulties=None, qtypes=None,
                    interview_role=None, limit=200,
                    validated_only: bool = True) -> list[dict]:
  sql, params = "SELECT * FROM questions WHERE validated = 1", []
  if not validated_only:
    sql = "SELECT * FROM questions WHERE 1 = 1"
  if topic_ids:
    sql += f" AND topic_id IN ({', '.join('?' for _ in topic_ids)})"
    params += list(topic_ids)
  if difficulties:
    sql += f" AND difficulty IN ({', '.join('?' for _ in difficulties)})"
    params += list(difficulties)
  if qtypes:
    sql += f" AND qtype IN ({', '.join('?' for _ in qtypes)})"
    params += list(qtypes)
  if interview_role:
    sql += " AND interview_role = ?"
    params.append(interview_role)
  sql += " ORDER BY id LIMIT ?"
  params.append(limit)
  return [_hydrate_question(r) for r in rows_to_dicts(conn.execute(sql, params).fetchall())]


def update_question(conn, qid, **fields) -> dict | None:
  allowed = {"qtype", "difficulty", "prompt", "options", "answer_key", "rubric",
             "explanation", "interview_role", "validated"}
  sets = []
  for k, v in fields.items():
    if k in allowed:
      sets.append((k, jdumps(v) if k in {"options", "answer_key", "rubric"} else v))
  if sets:
    conn.execute(
      f"UPDATE questions SET {', '.join(f'{k} = ?' for k, _ in sets)} WHERE id = ?",
      [v for _, v in sets] + [qid],
    )
    conn.commit()
  return get_question(conn, qid)


def delete_question(conn, qid) -> bool:
  cur = conn.execute("DELETE FROM questions WHERE id = ?", (qid,))
  conn.commit()
  return cur.rowcount > 0


def count_questions(conn) -> int:
  return conn.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]


def recent_question_ids(conn, user_id, limit=60) -> list[int]:
  return [r["question_id"] for r in conn.execute(
    """SELECT a.question_id FROM answers a JOIN attempts t ON t.id = a.attempt_id
       WHERE t.user_id = ? ORDER BY a.id DESC LIMIT ?""", (user_id, limit)).fetchall()]


def correct_question_ids(conn, user_id) -> set[int]:
  return {r["question_id"] for r in conn.execute(
    """SELECT DISTINCT a.question_id FROM answers a
       JOIN attempts t ON t.id = a.attempt_id
       WHERE t.user_id = ? AND a.correct = 1""",
    (user_id,)).fetchall()}


def missed_question_ids(conn, user_id, limit=40) -> list[int]:
  return [r["question_id"] for r in conn.execute(
    """SELECT a.question_id FROM answers a JOIN attempts t ON t.id = a.attempt_id
       WHERE t.user_id = ? AND a.correct = 0 ORDER BY a.id DESC LIMIT ?""",
    (user_id, limit)).fetchall()]


# ------------------------------------------------------------- attempts ---


def create_attempt(conn, user_id, mode, title="", topic_id=None, meta=None) -> dict:
  cur = conn.execute(
    """INSERT INTO attempts (user_id, mode, title, topic_id, meta, created_at)
       VALUES (?, ?, ?, ?, ?, ?) RETURNING id""",
    (user_id, mode, title, topic_id, jdumps(meta or {}), utcnow()),
  )
  new_id = cur.fetchone()["id"]
  conn.commit()
  return row_to_dict(conn.execute("SELECT * FROM attempts WHERE id = ?", (new_id,)).fetchone())


def finalize_attempt(conn, attempt_id, num, correct, pct, band, duration) -> None:
  conn.execute(
    """UPDATE attempts SET num_questions = ?, correct_count = ?, score_pct = ?,
       band = ?, duration_seconds = ? WHERE id = ?""",
    (num, correct, pct, band, duration, attempt_id),
  )
  conn.commit()


def add_answer(conn, attempt_id, question_id, user_response, points, max_points,
               correct, feedback, rubric_scores=None, time_seconds=0) -> None:
  conn.execute(
    """INSERT INTO answers (attempt_id, question_id, user_response, points, max_points,
                            correct, feedback, rubric_scores, time_seconds)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
    (attempt_id, question_id, user_response, points, max_points, int(bool(correct)),
     feedback, jdumps(rubric_scores), time_seconds),
  )


def get_attempt(conn, attempt_id) -> dict | None:
  row = row_to_dict(conn.execute("SELECT * FROM attempts WHERE id = ?", (attempt_id,)).fetchone())
  if row:
    row["meta"] = jloads(row["meta"], {})
  return row


def list_attempts(conn, user_id, mode=None, limit=50) -> list[dict]:
  sql, params = "SELECT * FROM attempts WHERE user_id = ?", [user_id]
  if mode:
    sql += " AND mode = ?"
    params.append(mode)
  sql += " ORDER BY id DESC LIMIT ?"
  params.append(limit)
  rows = rows_to_dicts(conn.execute(sql, params).fetchall())
  for r in rows:
    r["meta"] = jloads(r["meta"], {})
  return rows


def list_attempts_in_range(conn, user_id, start_iso: str, end_iso: str) -> list[dict]:
  rows = rows_to_dicts(conn.execute(
    "SELECT * FROM attempts WHERE user_id = ? AND num_questions > 0"
    " AND created_at >= ? AND created_at < ? ORDER BY id",
    (user_id, start_iso, end_iso)).fetchall())
  for r in rows:
    r["meta"] = jloads(r["meta"], {})
  return rows


def get_answers(conn, attempt_id) -> list[dict]:
  rows = rows_to_dicts(
    conn.execute("SELECT * FROM answers WHERE attempt_id = ? ORDER BY id", (attempt_id,)).fetchall()
  )
  for r in rows:
    r["rubric_scores"] = jloads(r["rubric_scores"])
  return rows


def user_totals(conn, user_id) -> dict:
  row = conn.execute(
    """SELECT COUNT(*) n, COALESCE(SUM(correct_count), 0) c,
              COALESCE(SUM(num_questions), 0) q, COALESCE(AVG(score_pct), 0) avg_pct,
              COALESCE(AVG(duration_seconds), 0) avg_dur
       FROM attempts WHERE user_id = ? AND num_questions > 0""", (user_id,)).fetchone()
  scores = [r["score_pct"] for r in conn.execute(
    "SELECT score_pct FROM attempts WHERE user_id = ? AND num_questions > 0"
    " ORDER BY id DESC LIMIT 10", (user_id,)).fetchall()]
  trend = None
  if len(scores) >= 2:
    half = max(1, len(scores) // 2)
    recent = sum(scores[:half]) / half
    older = sum(scores[half:]) / len(scores[half:])
    trend = round(recent - older, 1)
  return {"attempts": row["n"], "points": row["c"], "questions": row["q"],
          "avg_pct": row["avg_pct"], "avg_duration": row["avg_dur"],
          "trend_pp": trend}


# ------------------------------------------------------------- progress ---


def get_progress(conn, user_id, topic_id) -> dict | None:
  row = row_to_dict(conn.execute(
    "SELECT * FROM progress WHERE user_id = ? AND topic_id = ?", (user_id, topic_id)).fetchone())
  if row:
    row["formats_seen"] = jloads(row["formats_seen"], [])
  return row


def list_progress(conn, user_id) -> list[dict]:
  rows = rows_to_dicts(conn.execute(
    """SELECT p.*, t.slug AS topic_slug, t.title AS topic_title, t.category AS topic_category
       FROM progress p JOIN topics t ON t.id = p.topic_id WHERE p.user_id = ?""",
    (user_id,)).fetchall())
  for r in rows:
    r["formats_seen"] = jloads(r["formats_seen"], [])
  return rows


def upsert_progress(conn, user_id, topic_id, **fields) -> None:
  fields = dict(fields)
  if "formats_seen" in fields:
    fields["formats_seen"] = jdumps(fields["formats_seen"])
  cols = ["user_id", "topic_id"] + list(fields)
  conn.execute(
    f"""INSERT INTO progress ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})
        ON CONFLICT(user_id, topic_id) DO UPDATE SET
        {', '.join(f'{k} = excluded.{k}' for k in fields)}""",
    [user_id, topic_id] + list(fields.values()),
  )
  conn.commit()


# --------------------------------------------------------------- badges ---


def upsert_badge(conn, slug, name, description="", xp_reward=0) -> dict:
  conn.execute(
    """INSERT INTO badges (slug, name, description, xp_reward) VALUES (?, ?, ?, ?)
       ON CONFLICT(slug) DO UPDATE SET name=excluded.name,
         description=excluded.description, xp_reward=excluded.xp_reward""",
    (slug, name, description, xp_reward),
  )
  conn.commit()
  return row_to_dict(conn.execute("SELECT * FROM badges WHERE slug = ?", (slug,)).fetchone())


def award_badge(conn, user_id, badge_slug) -> dict | None:
  badge = row_to_dict(conn.execute("SELECT * FROM badges WHERE slug = ?", (badge_slug,)).fetchone())
  if not badge:
    return None
  try:
    conn.execute("INSERT INTO user_badges (user_id, badge_id, earned_at) VALUES (?, ?, ?)",
                 (user_id, badge["id"], utcnow()))
    conn.commit()
  except IntegrityError:
    return None
  return badge


def user_badges(conn, user_id) -> list[dict]:
  return rows_to_dicts(conn.execute(
    """SELECT b.*, ub.earned_at FROM badges b JOIN user_badges ub ON ub.badge_id = b.id
       WHERE ub.user_id = ? ORDER BY ub.earned_at""", (user_id,)).fetchall())


# ---------------------------------------------------------------- daily ---


def daily_done(conn, user_id, day) -> dict | None:
  return row_to_dict(conn.execute(
    "SELECT * FROM daily_completion WHERE user_id = ? AND day = ?", (user_id, day)).fetchone())


def mark_daily_done(conn, user_id, day, attempt_id, xp) -> None:
  conn.execute("INSERT INTO daily_completion (user_id, day, attempt_id, xp_earned)"
               " VALUES (?, ?, ?, ?) ON CONFLICT(user_id, day) DO NOTHING",
               (user_id, day, attempt_id, xp))
  conn.commit()


# ------------------------------------------------------------ scenarios ---


def upsert_scenario(conn, slug, title, category, briefing, steps, max_points) -> None:
  conn.execute(
    """INSERT INTO scenarios (slug, title, category, briefing, steps, max_points)
       VALUES (?, ?, ?, ?, ?, ?)
       ON CONFLICT(slug) DO UPDATE SET title=excluded.title, category=excluded.category,
         briefing=excluded.briefing, steps=excluded.steps, max_points=excluded.max_points""",
    (slug, title, category, briefing, jdumps(steps), max_points),
  )
  conn.commit()


def get_scenario(conn, slug) -> dict | None:
  row = row_to_dict(conn.execute("SELECT * FROM scenarios WHERE slug = ?", (slug,)).fetchone())
  if row:
    row["steps"] = jloads(row["steps"], [])
  return row


def list_scenarios(conn) -> list[dict]:
  rows = rows_to_dicts(conn.execute("SELECT * FROM scenarios ORDER BY id").fetchall())
  for r in rows:
    r["steps"] = jloads(r["steps"], [])
  return rows


# --------------------------------------------------------------- tracks ---


def upsert_track(conn, slug, name, vendor, topic_slugs, description="") -> None:
  conn.execute(
    """INSERT INTO tracks (slug, name, vendor, topic_slugs, description)
       VALUES (?, ?, ?, ?, ?)
       ON CONFLICT(slug) DO UPDATE SET name=excluded.name, vendor=excluded.vendor,
         topic_slugs=excluded.topic_slugs, description=excluded.description""",
    (slug, name, vendor, jdumps(topic_slugs), description),
  )
  conn.commit()


def get_track(conn, slug) -> dict | None:
  row = row_to_dict(conn.execute("SELECT * FROM tracks WHERE slug = ?", (slug,)).fetchone())
  if row:
    row["topic_slugs"] = jloads(row["topic_slugs"], [])
  return row


def list_tracks(conn) -> list[dict]:
  rows = rows_to_dicts(conn.execute("SELECT * FROM tracks ORDER BY id").fetchall())
  for r in rows:
    r["topic_slugs"] = jloads(r["topic_slugs"], [])
  return rows


# ---------------------------------------------------- academy protocols ---


PROTOCOL_FIELDS = ("port", "service", "full_name", "transport", "category",
                   "purpose", "how_it_works", "apps", "security", "vulns",
                   "nmap", "wireshark", "hardening", "scenario",
                   "memory_trick", "risk", "port_note")


def _hydrate_protocol(row: dict) -> dict:
  row["apps"] = jloads(row.get("apps"), [])
  return row


def upsert_protocol(conn, entry: dict) -> dict:
  values = dict(entry)
  values["apps"] = jdumps(values.get("apps", []))
  cols = [c for c in PROTOCOL_FIELDS if c in values]
  conn.execute(
    f"""INSERT INTO protocols ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})
        ON CONFLICT(port) DO UPDATE SET
        {', '.join(f'{c} = excluded.{c}' for c in cols if c != 'port')}""",
    [values[c] for c in cols],
  )
  conn.commit()
  return get_protocol_by_port(conn, values["port"])


def get_protocol_by_port(conn, port: int) -> dict | None:
  row = row_to_dict(conn.execute("SELECT * FROM protocols WHERE port = ?", (port,)).fetchone())
  return _hydrate_protocol(row) if row else None


def list_protocols(conn, category: str | None = None,
                   transport: str | None = None, risk: str | None = None,
                   q: str | None = None) -> list[dict]:
  sql = "SELECT * FROM protocols WHERE 1 = 1"
  params: list = []
  if category:
    sql += " AND category = ?"
    params.append(category)
  if transport:
    sql += " AND transport = ?"
    params.append(transport)
  if risk:
    sql += " AND risk = ?"
    params.append(risk)
  if q:
    sql += " AND (CAST(port AS TEXT) LIKE ? OR LOWER(service) LIKE ? OR LOWER(full_name) LIKE ?)"
    like = f"%{q.strip().lower()}%"
    params += [like, like, like]
  sql += " ORDER BY port"
  return [_hydrate_protocol(r) for r in rows_to_dicts(conn.execute(sql, params).fetchall())]


def count_protocols(conn) -> int:
  return conn.execute("SELECT COUNT(*) c FROM protocols").fetchone()["c"]


def user_scoreboard(conn) -> list[dict]:
  """Every user with lifetime XP + attempt aggregates, XP ordered."""
  return rows_to_dicts(conn.execute(
    """SELECT u.id AS user_id, u.display_name, u.xp,
              COUNT(a.id) AS attempts,
              COALESCE(SUM(a.num_questions), 0) AS questions,
              COALESCE(AVG(a.score_pct), 0) AS avg_pct
       FROM users u LEFT JOIN attempts a
         ON a.user_id = u.id AND a.num_questions > 0
       GROUP BY u.id, u.display_name, u.xp
       ORDER BY u.xp DESC, u.id""").fetchall())


def attempt_rows_in_range(conn, start_iso: str, end_iso: str) -> list[dict]:
  return rows_to_dicts(conn.execute(
    "SELECT user_id, score_pct, mode, num_questions FROM attempts"
    " WHERE num_questions > 0 AND created_at >= ? AND created_at < ?",
    (start_iso, end_iso)).fetchall())


def badge_rewards_in_range(conn, start_iso: str, end_iso: str) -> list[dict]:
  return rows_to_dicts(conn.execute(
    """SELECT ub.user_id, b.xp_reward FROM user_badges ub
       JOIN badges b ON b.id = ub.badge_id
       WHERE ub.earned_at >= ? AND ub.earned_at < ?""",
    (start_iso, end_iso)).fetchall())





# --------------------------------------------------- academy flashcards ---


def get_flash(conn, user_id: int, port: int) -> dict | None:
  return row_to_dict(conn.execute(
    "SELECT * FROM flash_reviews WHERE user_id = ? AND port = ?",
    (user_id, port)).fetchone())


def upsert_flash(conn, user_id: int, port: int, box: int, next_review: str,
                 last_result: str, last_review: str, reviews: int) -> None:
  conn.execute(
    """INSERT INTO flash_reviews (user_id, port, box, next_review, last_result,
                                  last_review, reviews)
       VALUES (?, ?, ?, ?, ?, ?, ?)
       ON CONFLICT(user_id, port) DO UPDATE SET box = excluded.box,
         next_review = excluded.next_review, last_result = excluded.last_result,
         last_review = excluded.last_review, reviews = excluded.reviews""",
    (user_id, port, box, next_review, last_result, last_review, reviews))
  conn.commit()


def due_flash(conn, user_id: int, today: str) -> list[dict]:
  return rows_to_dicts(conn.execute(
    """SELECT f.box, f.reviews, f.next_review,
              p.port, p.service, p.full_name, p.category
       FROM flash_reviews f JOIN protocols p ON p.port = f.port
       WHERE f.user_id = ? AND (f.next_review = '' OR f.next_review <= ?)
       ORDER BY f.box, f.next_review, f.port""", (user_id, today)).fetchall())


def unseen_flash(conn, user_id: int) -> list[dict]:
  return rows_to_dicts(conn.execute(
    """SELECT 0 AS box, 0 AS reviews, '' AS next_review,
              p.port, p.service, p.full_name, p.category
       FROM protocols p
       WHERE p.port NOT IN (SELECT port FROM flash_reviews WHERE user_id = ?)
       ORDER BY p.port""", (user_id,)).fetchall())


def list_flash(conn, user_id: int) -> list[dict]:
  """Every reviewed card for the schedule view, soonest due first."""
  return rows_to_dicts(conn.execute(
    """SELECT f.box, f.reviews, f.next_review, f.last_result,
              p.port, p.service, p.full_name, p.category
       FROM flash_reviews f JOIN protocols p ON p.port = f.port
       WHERE f.user_id = ?
       ORDER BY f.next_review, f.box, f.port""", (user_id,)).fetchall())


# ------------------------------------------------- academy certificates ---

_VERIFY_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def generate_verify_id() -> str:
  return "XS-" + "".join(secrets.choice(_VERIFY_ALPHABET) for _ in range(8))


def get_certificate(conn, user_id: int, level: int) -> dict | None:
  return row_to_dict(conn.execute(
    "SELECT * FROM certificates WHERE user_id = ? AND level = ?",
    (user_id, level)).fetchone())


def get_certificate_by_verify(conn, verify_id: str) -> dict | None:
  row = row_to_dict(conn.execute(
    """SELECT c.*, u.display_name FROM certificates c
       JOIN users u ON u.id = c.user_id
       WHERE c.verify_id = ?""", (verify_id.strip().upper(),)).fetchone())
  return row


def list_certificates(conn, user_id: int) -> list[dict]:
  return rows_to_dicts(conn.execute(
    "SELECT * FROM certificates WHERE user_id = ? ORDER BY level",
    (user_id,)).fetchall())


def issue_certificate(conn, user_id: int, level: int, score_pct: float,
                      attempt_id: int) -> dict:
  """Idempotent per user+level: the first pass keeps its original verify ID."""
  existing = get_certificate(conn, user_id, level)
  if existing:
    return existing
  for _ in range(5):
    try:
      cur = conn.execute(
        """INSERT INTO certificates (user_id, level, verify_id, score_pct,
                                     attempt_id, issued_at)
           VALUES (?, ?, ?, ?, ?, ?) RETURNING id""",
        (user_id, level, generate_verify_id(), score_pct, attempt_id, utcnow()))
      new_id = cur.fetchone()["id"]
      conn.commit()
      return row_to_dict(conn.execute(
        "SELECT * FROM certificates WHERE id = ?", (new_id,)).fetchone())
    except IntegrityError:
      conn.rollback()
      continue
  raise RuntimeError("could not mint a unique certificate ID")


def academy_exam_attempts(conn, user_id: int) -> list[dict]:
  rows = rows_to_dicts(conn.execute(
    "SELECT * FROM attempts WHERE user_id = ? AND mode = 'exam' ORDER BY id",
    (user_id,)).fetchall())
  for r in rows:
    r["meta"] = jloads(r["meta"], {})
  return rows


# ---------------------------------------------------------- transcripts ---


def add_transcript(conn, user_id, kind, text, attempt_id=None) -> int:
  cur = conn.execute(
    "INSERT INTO transcripts (user_id, attempt_id, kind, text, created_at) VALUES (?, ?, ?, ?, ?) RETURNING id",
    (user_id, attempt_id, kind, text, utcnow()),
  )
  new_id = cur.fetchone()["id"]
  conn.commit()
  return new_id


# ---------------------------------------------------------------- audit ---


def log_audit(conn, action, detail="", user_id=None) -> None:
  conn.execute("INSERT INTO audit (user_id, action, detail, created_at) VALUES (?, ?, ?, ?)",
               (user_id, action, detail, utcnow()))
  conn.commit()


def recent_audit(conn, limit=100) -> list[dict]:
  return rows_to_dicts(
    conn.execute("SELECT * FROM audit ORDER BY id DESC LIMIT ?", (limit,)).fetchall())


# ------------------------------------------------------------ ai feedback ---


def log_ai_feedback(conn, user_id, attempt_id, question_id, provider, points,
                    agree) -> None:
  conn.execute(
    "INSERT INTO ai_feedback (user_id, attempt_id, question_id, provider, points,"
    " agree, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
    (user_id, attempt_id, question_id, provider, points, int(bool(agree)), utcnow()))
  conn.commit()


def list_ai_feedback(conn, attempt_id) -> list[dict]:
  return rows_to_dicts(conn.execute(
    "SELECT * FROM ai_feedback WHERE attempt_id = ? ORDER BY id", (attempt_id,)).fetchall())


# -------------------------------------------------------- rate limiting ---


def rate_allowed(conn, ip: str, bucket: str, limit: int, window: float,
                 now: float | None = None) -> bool:
  """Fixed-window throttle shared across workers through the database.

  Returns True when the call is allowed, and records it. The increment is a
  single atomic upsert; two requests landing in the same instant at the exact
  boundary may both pass — acceptable looseness for a throttle.
  """
  now = time.time() if now is None else float(now)
  conn.execute(RATE_HITS_DDL)
  conn.execute(
    """INSERT INTO rate_hits (ip, bucket, window_start, count) VALUES (?, ?, ?, 1)
       ON CONFLICT(ip, bucket) DO UPDATE SET
         window_start = CASE WHEN (? - rate_hits.window_start) >= ?
                             THEN excluded.window_start ELSE rate_hits.window_start END,
         count = CASE WHEN (? - rate_hits.window_start) >= ?
                      THEN 1 ELSE rate_hits.count + 1 END""",
    (ip, bucket, now, now, window, now, window),
  )
  conn.commit()
  row = conn.execute("SELECT count FROM rate_hits WHERE ip = ? AND bucket = ?",
                     (ip, bucket)).fetchone()
  return (row["count"] if row else 0) <= limit
