"""Academy progression: ranks, academy badges, leaderboards.

All scores derive server-side from attempts/answers/progress — clients never
submit scores, so there is nothing to forge. Period XP (weekly/monthly) is
recomputed from attempts + badge rewards in the window; no XP-ledger table
is needed because every XP source is timestamped already.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .. import repositories as repo
from ..seed.academy import ACADEMY_LEVELS
from .gamification import xp_for_attempt, xp_level

ACADEMY_RANKS = [
  (0, "Network Rookie"), (10, "Port Explorer"), (20, "Protocol Apprentice"),
  (30, "Network Technician"), (45, "Protocol Specialist"),
  (55, "Network Analyst"), (65, "Security Investigator"),
  (75, "Advanced Network Engineer"), (85, "Protocol Expert"),
  (95, "Network Master"),
]


def academy_slugs() -> list[str]:
  seen: list[str] = []
  for _, _, _, slugs in ACADEMY_LEVELS:
    for s in slugs:
      if s not in seen:
        seen.append(s)
  return seen


def academy_mastery(conn, user_id: int) -> float:
  """Mean mastery over every academy topic (untouched counts as 0)."""
  by_slug = {r["topic_slug"]: r for r in repo.list_progress(conn, user_id)}
  slugs = academy_slugs()
  if not slugs:
    return 0.0
  total = sum(float(by_slug.get(s, {}).get("mastery", 0)) for s in slugs)
  return round(total / len(slugs), 1)


def academy_rank(mastery: float) -> dict:
  rank, title = 1, ACADEMY_RANKS[0][1]
  for i, (need, name) in enumerate(ACADEMY_RANKS, start=1):
    if mastery >= need:
      rank, title = i, name
  nxt = ACADEMY_RANKS[rank][1] if rank < len(ACADEMY_RANKS) else None
  nxt_at = ACADEMY_RANKS[rank][0] if rank < len(ACADEMY_RANKS) else None
  return {"rank": rank, "title": title, "next_title": nxt, "next_at": nxt_at}


def _iso(dt: datetime) -> str:
  return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def week_range(today: datetime | None = None) -> tuple[str, str]:
  now = today or datetime.now(timezone.utc)
  monday = (now - timedelta(days=now.weekday())).replace(
    hour=0, minute=0, second=0, microsecond=0)
  return _iso(monday), _iso(monday + timedelta(days=7))


def month_range(today: datetime | None = None) -> tuple[str, str]:
  now = today or datetime.now(timezone.utc)
  start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
  if start.month == 12:
    end = start.replace(year=start.year + 1, month=1)
  else:
    end = start.replace(month=start.month + 1)
  return _iso(start), _iso(end)


def period_rows(conn, start: str, end: str) -> list[dict]:
  """Per-user period performance: XP recomputed from timestamped sources."""
  xp: dict[int, int] = {}
  scores: dict[int, list[float]] = {}
  questions: dict[int, int] = {}
  for r in repo.attempt_rows_in_range(conn, start, end):
    uid = r["user_id"]
    xp[uid] = xp.get(uid, 0) + xp_for_attempt(r["score_pct"], r["mode"],
                                              r["num_questions"])
    scores.setdefault(uid, []).append(r["score_pct"])
    questions[uid] = questions.get(uid, 0) + r["num_questions"]
  for r in repo.badge_rewards_in_range(conn, start, end):
    xp[r["user_id"]] = xp.get(r["user_id"], 0) + int(r["xp_reward"] or 0)
  names = {u["id"]: u for u in repo.list_users(conn, limit=100000)}
  out = []
  for uid, total in xp.items():
    u = names.get(uid, {})
    avg = round(sum(scores.get(uid, [0])) / len(scores.get(uid, [0])), 1)
    out.append({"user_id": uid,
                "display_name": u.get("display_name") or "Anonymous",
                "xp": total, "accuracy": avg,
                "questions": questions.get(uid, 0),
                "level": xp_level(int(u.get("xp", 0)))[1]})
  out.sort(key=lambda r: (-r["xp"], -r["accuracy"], r["user_id"]))
  return out


def leaderboard(conn, scope: str = "global", limit: int = 50) -> dict:
  if scope in {"weekly", "monthly"}:
    start, end = week_range() if scope == "weekly" else month_range()
    rows = period_rows(conn, start, end)
  else:
    scope = "global"
    rows = [{"user_id": r["user_id"],
             "display_name": r["display_name"] or "Anonymous",
             "xp": r["xp"], "accuracy": round(r["avg_pct"], 1),
             "questions": r["questions"],
             "level": xp_level(r["xp"])[1]}
            for r in repo.user_scoreboard(conn) if r["xp"] > 0]
    rows.sort(key=lambda r: (-r["xp"], -r["accuracy"], r["user_id"]))
  entries = [{**r, "rank": i + 1} for i, r in enumerate(rows)]
  shown = entries[:max(1, limit)]
  return {"scope": scope, "total": len(entries), "entries": shown}


def user_position(conn, user_id: int, scope: str = "global") -> dict:
  board = leaderboard(conn, scope=scope, limit=100000)
  for e in board["entries"]:
    if e["user_id"] == user_id:
      return {"rank": e["rank"], "total": board["total"], "entry": e}
  return {"rank": None, "total": board["total"], "entry": None}


FLASH_INTERVALS = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}


def flash_deck(conn, user_id: int, count: int = 12,
               today: str | None = None) -> list[dict]:
  """Due cards first (weakest boxes first), then unseen ports to fill."""
  today = today or datetime.now(timezone.utc).date().isoformat()
  deck = repo.due_flash(conn, user_id, today)
  if len(deck) < count:
    deck += repo.unseen_flash(conn, user_id)[:count - len(deck)]
  return deck[:count]


def flash_schedule(conn, user_id: int,
                   today: str | None = None) -> dict:
  """Spaced-repetition overview: due count, per-box counts, full card list."""
  today = today or datetime.now(timezone.utc).date().isoformat()
  cards = repo.list_flash(conn, user_id)
  boxes = {str(b): 0 for b in range(6)}
  due = 0
  for c in cards:
    boxes[str(min(5, max(0, int(c.get("box", 0)))))] += 1
    if not c.get("next_review") or c["next_review"] <= today:
      due += 1
  return {"due": due, "reviewed": len(cards),
          "total": repo.count_protocols(conn), "boxes": boxes, "cards": cards}


def flash_review(conn, user: dict, port: int, result: str,
                 today: str | None = None) -> dict:
  """Record one flashcard review. +1 XP once per card per day (no farming)."""
  from .gamification import update_streak
  if result not in {"know", "practice", "dontknow"}:
    raise ValueError("unknown result")
  today = today or datetime.now(timezone.utc).date().isoformat()
  row = repo.get_flash(conn, user["id"], port) or {}
  box = int(row.get("box", 0))
  if result == "know":
    box = min(5, box + 1)
  elif result == "practice":
    box = max(1, box)
  else:
    box = 1
  due = (datetime.fromisoformat(today) +
         timedelta(days=FLASH_INTERVALS[box])).date().isoformat()
  first_today = row.get("last_review", "") != today
  xp = 1 if first_today else 0
  repo.upsert_flash(conn, user["id"], port, box, due, result, today,
                    int(row.get("reviews", 0)) + 1)
  streak = update_streak(user, today)
  repo.update_user(conn, user["id"], xp=int(user["xp"]) + xp,
                   streak_count=streak, streak_last_date=today)
  return {"port": port, "box": box, "next_review": due, "xp_earned": xp}


def _award(conn, user_id: int, slug: str) -> list[str]:
  badge = repo.award_badge(conn, user_id, slug)
  if not badge:
    return []
  user = repo.get_user_by_id(conn, user_id)
  repo.update_user(conn, user_id, xp=int(user["xp"]) + int(badge["xp_reward"]))
  return [slug]


PASS_MARK = 80.0
LAB_CATEGORY = "Academy Lab"


def level_of(meta: dict | None) -> int | None:
  """Academy level from attempt metadata; tolerates digit strings."""
  lvl = (meta or {}).get("academy_level")
  if isinstance(lvl, str) and lvl.isdigit():
    lvl = int(lvl)
  return lvl if lvl in {1, 2, 3, 4, 5, 6} else None


def level_topic_ids(conn, level: int) -> tuple[str, list[int]]:
  """Title + topic ids for one academy level; raises ValueError if unknown."""
  for lvl, title, _, slugs in ACADEMY_LEVELS:
    if lvl == level:
      by_slug = {t["slug"]: t["id"] for t in repo.list_topics(conn)}
      return title, [by_slug[s] for s in slugs if s in by_slug]
  raise ValueError("unknown level")


def exam_status(conn, user_id: int) -> list[dict]:
  """Per-level exam state from graded attempts + issued certificates."""
  best: dict[int, list[float]] = {}
  for a in repo.academy_exam_attempts(conn, user_id):
    lvl = level_of(a.get("meta"))
    if lvl is not None:
      best.setdefault(lvl, []).append(float(a["score_pct"]))
  certs = {c["level"]: c["verify_id"]
           for c in repo.list_certificates(conn, user_id)}
  out = []
  for lvl, title, _, _ in ACADEMY_LEVELS:
    scores = best.get(lvl, [])
    top = max(scores) if scores else None
    out.append({"level": lvl, "title": title, "attempts": len(scores),
                "best_score": top,
                "passed": top is not None and top >= PASS_MARK,
                "certificate": certs.get(lvl)})
  return out


def academy_report(conn, user_id: int) -> dict:
  """Academy-scoped learning report: levels, exams, certs, weak/strong."""
  by_slug = {r["topic_slug"]: r for r in repo.list_progress(conn, user_id)}
  titles = {t["slug"]: t["title"] for t in repo.list_topics(conn)}
  levels = []
  for lvl, title, _, slugs in ACADEMY_LEVELS:
    ms = [float(by_slug.get(s, {}).get("mastery", 0)) for s in slugs]
    levels.append({"level": lvl, "title": title,
                   "mastery": round(sum(ms) / len(ms), 1) if ms else 0.0,
                   "topics": len(slugs), "best_exam": None, "passed": False})
  for st, rep in zip(exam_status(conn, user_id), levels):
    rep["best_exam"] = st["best_score"]
    rep["passed"] = st["passed"]
  slugs = set(academy_slugs())
  seen = [(s, r) for s, r in by_slug.items() if s in slugs and r.get("seen")]
  weak = sorted([titles.get(s, s) for s, r in seen if r.get("weak")])[:5]
  strong = sorted([titles.get(s, s) for s, r in seen
                   if float(r.get("mastery", 0)) >= 80])[:5]
  sched = flash_schedule(conn, user_id)
  mastery = academy_mastery(conn, user_id)
  return {"mastery": mastery, "rank_title": academy_rank(mastery)["title"],
          "levels": levels,
          "exams_passed": sum(1 for r in levels if r["passed"]),
          "certificates": repo.list_certificates(conn, user_id),
          "weak": weak, "strong": strong,
          "flash_due": sched["due"], "flash_reviewed": sched["reviewed"]}


def lab_summaries(conn) -> list[dict]:
  return [{"slug": s["slug"], "title": s["title"], "category": s["category"],
           "briefing": s["briefing"][:220], "steps": len(s["steps"]),
           "max_points": s["max_points"]}
          for s in repo.list_scenarios(conn) if s["category"] == LAB_CATEGORY]


def check_academy_badges(conn, user: dict) -> list[str]:
  """Award academy badges from demonstrated progress. Idempotent."""
  user_id = user["id"]
  rows = {r["topic_slug"]: r for r in repo.list_progress(conn, user_id)}
  seen = lambda s: int(rows.get(s, {}).get("seen", 0))  # noqa: E731
  mastery = lambda s: float(rows.get(s, {}).get("mastery", 0))  # noqa: E731
  earned: list[str] = []
  if seen("network-ports-protocols") >= 25:
    earned += _award(conn, user_id, "port-scanner")
  if mastery("network-ports-protocols") >= 60:
    earned += _award(conn, user_id, "protocol-investigator")
  if mastery("dns-dhcp-http") >= 60:
    earned += _award(conn, user_id, "http-explorer")
  if seen("dns-dhcp-http") >= 15:
    earned += _award(conn, user_id, "dns-detective")
  if mastery("tcp-udp") >= 60:
    earned += _award(conn, user_id, "tcp-specialist")
  if seen("tcp-udp") >= 20:
    earned += _award(conn, user_id, "udp-specialist")
  if mastery("wireshark-packets") >= 60:
    earned += _award(conn, user_id, "wireshark-analyst")
  if mastery("wireshark-packets") >= 50 and seen("tcp-udp") >= 10:
    earned += _award(conn, user_id, "packet-hunter")
  if mastery("firewalls-network-security") >= 60:
    earned += _award(conn, user_id, "firewall-defender")
  if academy_mastery(conn, user_id) >= 85:
    earned += _award(conn, user_id, "networking-master")
  return earned
