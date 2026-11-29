"""Question selection: adaptive difficulty + weak-topic priority + revision requeue.

When the caller leaves difficulty open, the engine picks a band from the
learner's demonstrated mastery (strugglers get foundations, strong learners
get stretched), widening back to the full pool rather than short-changing
the requested count. Weak and review-due topics sort first in mixed sets.
"""
from __future__ import annotations

import random
from datetime import date

from .. import repositories as repo

PUBLIC_FIELDS = ("id", "topic_id", "qtype", "difficulty", "prompt", "options", "interview_role")


def to_public(question: dict, topic_slug: str) -> dict:
  return {
    "id": question["id"],
    "topic_slug": topic_slug,
    "qtype": question["qtype"],
    "difficulty": question["difficulty"],
    "prompt": question["prompt"],
    "options": question.get("options"),
    "interview_role": question.get("interview_role", ""),
  }


def adaptive_band(conn, user_id: int, topic_ids: list[int] | None = None,
                  ) -> list[int] | None:
  """Difficulty band from demonstrated mastery; None while unknown."""
  rows = repo.list_progress(conn, user_id)
  if topic_ids:
    wanted = set(topic_ids)
    rows = [r for r in rows if r["topic_id"] in wanted]
  if sum(r["seen"] for r in rows) < 3:
    return None
  avg = sum(r["mastery"] for r in rows) / len(rows)
  if avg < 30:
    return [1, 2]
  if avg < 70:
    return [1, 2, 3]
  if avg < 90:
    return [2, 3, 4]
  return [3, 4, 5]


def priority_topic_ids(conn, user_id: int) -> set[int]:
  """Weak or review-due topics: struggling areas get served first."""
  today = date.today().isoformat()
  out = set()
  for r in repo.list_progress(conn, user_id):
    if r["weak"] or (r["next_review"] and r["next_review"] <= today):
      out.add(r["topic_id"])
  return out


def generate(conn, user_id: int, topic_ids: list[int] | None = None,
             difficulties: list[int] | None = None, qtypes: list[str] | None = None,
             count: int = 10, include_revision: bool = True,
             seed=None) -> list[dict]:
  auto = difficulties is None
  if auto:
    difficulties = adaptive_band(conn, user_id, topic_ids)
  pool = repo.query_questions(conn, topic_ids=topic_ids, difficulties=difficulties,
                              qtypes=qtypes, limit=5000)
  if auto and len(pool) < count:
    pool = repo.query_questions(conn, topic_ids=topic_ids, difficulties=None,
                                qtypes=qtypes, limit=5000)
  if not pool:
    return []
  rng = random.Random(seed)
  by_id = {q["id"]: q for q in pool}

  picked: list[dict] = []
  if include_revision:
    missed = [by_id[i] for i in repo.missed_question_ids(conn, user_id) if i in by_id]
    rng.shuffle(missed)
    picked += missed[: max(1, count // 3)]

  recent = set(repo.recent_question_ids(conn, user_id))
  mastered = set(repo.correct_question_ids(conn, user_id))
  picked_ids = {q["id"] for q in picked}
  fresh = [q for q in pool
           if q["id"] not in recent and q["id"] not in picked_ids
           and q["id"] not in mastered]
  rest = [q for q in pool if q["id"] not in picked_ids and q not in fresh
          and q["id"] not in mastered]
  rng.shuffle(fresh)
  rng.shuffle(rest)
  priority = priority_topic_ids(conn, user_id)
  if priority:
    fresh.sort(key=lambda q: 0 if q["topic_id"] in priority else 1)
    rest.sort(key=lambda q: 0 if q["topic_id"] in priority else 1)
  picked += fresh + rest
  if len(picked) < count and mastered:
    # Pool exhausted: rotate back through mastered questions, weakest first.
    used = {q["id"] for q in picked} | picked_ids
    refill = [q for q in pool if q["id"] not in used]
    rng.shuffle(refill)
    if priority:
      refill.sort(key=lambda q: 0 if q["topic_id"] in priority else 1)
    picked += refill
  return picked[:count]
