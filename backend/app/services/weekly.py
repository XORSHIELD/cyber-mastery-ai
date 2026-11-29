"""Weekly challenge: deterministic per-ISO-week set (same for everyone).

Eight core questions (difficulty 2-3), two scenario/troubleshooting questions,
and two revision questions drawn from the learner's misses when available.
Completion reuses the daily_completion table with "W"-prefixed week keys.
"""
from __future__ import annotations

import random
from datetime import date

from .. import repositories as repo
from ..services import question_engine

SECTIONS = (
  ("core", "Core set", 8),
  ("scenarios", "Scenario drills", 2),
  ("revision", "Revision", 2),
)


def week_str(day: date | None = None) -> str:
  year, week, _ = (day or date.today()).isocalendar()
  return f"{year}-W{week:02d}"


def completion_key(week: str | None = None) -> str:
  return f"W{week or week_str()}"


def build_weekly(conn, user_id: int, week: str | None = None) -> dict:
  week = week or week_str()
  rng = random.Random(f"xorshield-weekly-{week}")
  missed = repo.missed_question_ids(conn, user_id, limit=40)
  slugs = {t["id"]: t["slug"] for t in repo.list_topics(conn)}

  core_pool = repo.query_questions(conn, difficulties=[2, 3], limit=5000)
  scen_pool = repo.query_questions(conn, qtypes=["scenario", "troubleshooting"],
                                   limit=2000)

  def sample(pool, n, exclude=()):
    taken = set(exclude)
    cands = [q for q in pool if q["id"] not in taken]
    rng.shuffle(cands)
    return cands[:n]

  core = sample(core_pool, 8)
  used = [q["id"] for q in core]
  scenarios = sample(scen_pool, 2, used) or sample(core_pool, 2, used)
  used += [q["id"] for q in scenarios]
  revision = []
  for mid in missed:
    q = repo.get_question(conn, mid)
    if q and q["id"] not in used:
      revision.append(q)
    if len(revision) == 2:
      break
  if len(revision) < 2:
    revision += sample(core_pool, 2 - len(revision), used + [q["id"] for q in revision])

  sections = []
  for (key, label, _), qs in zip(SECTIONS, [core, scenarios, revision]):
    sections.append({"key": key, "label": label, "question_ids": [q["id"] for q in qs]})
  questions = [question_engine.to_public(q, slugs.get(q["topic_id"], "general"))
               for q in core + scenarios + revision]
  return {"week": week, "sections": sections, "questions": questions,
          "completed": repo.daily_done(conn, user_id, completion_key(week)) is not None}
