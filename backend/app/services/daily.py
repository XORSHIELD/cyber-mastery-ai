"""Daily challenge: deterministic per-day set (same for everyone, like Wordle).

Five quick questions, one technical challenge, one real-world scenario, and
one revision question drawn from the learner's misses when available.
"""
from __future__ import annotations

import random
from datetime import date

from .. import repositories as repo

SECTIONS = (
  ("quick", "Quick-fire", 5),
  ("technical", "Technical challenge", 1),
  ("scenario", "Real-world scenario", 1),
  ("revision", "Revision", 1),
)


def today_str() -> str:
  return date.today().isoformat()


def build_daily(conn, user_id: int, day: str | None = None) -> dict:
  day = day or today_str()
  rng = random.Random(f"xorshield-daily-{day}")
  missed = repo.missed_question_ids(conn, user_id, limit=40)

  quick_pool = repo.query_questions(conn, difficulties=[1, 2], limit=5000)
  tech_pool = repo.query_questions(conn, difficulties=[3, 4], limit=5000)
  scen_pool = repo.query_questions(conn, qtypes=["scenario", "troubleshooting", "decision"],
                                   limit=5000)

  def sample(pool, n, exclude=()):
    cands = [q for q in pool if q["id"] not in set(exclude)]
    rng.shuffle(cands)
    return cands[:n]

  quick = sample(quick_pool, 5)
  used = [q["id"] for q in quick]
  technical = sample(tech_pool, 1, used)
  used += [q["id"] for q in technical]
  scenario = sample(scen_pool, 1, used) or sample(quick_pool, 1, used)
  used += [q["id"] for q in scenario]
  revision = []
  for mid in missed:
    q = repo.get_question(conn, mid)
    if q and q["id"] not in used:
      revision = [q]
      break
  if not revision:
    revision = sample(quick_pool, 1, used)

  sections = []
  for (key, label, _), qs in zip(SECTIONS, [quick, technical, scenario, revision]):
    sections.append({"key": key, "label": label, "question_ids": [q["id"] for q in qs]})
  questions = []
  for q in quick + technical + scenario + revision:
    topic = repo.get_topic_by_slug(conn, _slug_of(conn, q["topic_id"]))
    questions.append(_public(q, topic["slug"] if topic else "general"))
  return {"day": day, "sections": sections, "questions": questions,
          "completed": repo.daily_done(conn, user_id, day) is not None}


_topic_cache: dict[int, str] = {}


def _slug_of(conn, topic_id: int) -> str:
  if topic_id not in _topic_cache:
    row = conn.execute("SELECT slug FROM topics WHERE id = ?", (topic_id,)).fetchone()
    _topic_cache[topic_id] = row["slug"] if row else "general"
  return _topic_cache[topic_id]


def _public(q: dict, slug: str) -> dict:
  return {"id": q["id"], "topic_slug": slug, "qtype": q["qtype"],
          "difficulty": q["difficulty"], "prompt": q["prompt"],
          "options": q.get("options"), "interview_role": q.get("interview_role", "")}
