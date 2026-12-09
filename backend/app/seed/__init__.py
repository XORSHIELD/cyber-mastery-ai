"""Original seed content + idempotent loader. All lessons/questions are written for XORSHIELD.

Usage:  python -m app.seed
"""
from __future__ import annotations

from .. import repositories as repo
from ..database import connect, init_db
from ..services.gamification import BADGE_DEFS
from .academy import PROTOCOLS
from .labs import LABS
from .lessons_academy import LESSONS_ACADEMY
from .lessons_depth import LESSONS_DEPTH
from .lessons_rest import LESSONS_REST
from .questions_core import QUESTIONS_CORE
from .questions_depth import QUESTIONS_DEPTH
from .questions_formats import QUESTIONS_FORMATS
from .questions_interview import QUESTIONS_INTERVIEW
from .questions_net import QUESTIONS_NET
from .questions_ports_advanced import QUESTIONS_PORTS_ADVANCED
from .scenarios import SCENARIOS
from .topics import LESSONS, TOPICS
from .tracks import TRACKS


def seed_conn(conn) -> dict:
  """Load content into an open connection. Safe to re-run: inserts only what
  is missing (matched by topic+title / topic+prompt), never wipes users."""
  topics = {}
  for i, (slug, title, category, level, desc) in enumerate(TOPICS):
    topics[slug] = repo.upsert_topic(conn, slug, title, category, desc, ord=i, level=level)

  have_lessons = {(r["topic_id"], r["title"]) for r in
                  conn.execute("SELECT topic_id, title FROM lessons").fetchall()}
  all_lessons = dict(LESSONS)
  for slug, lessons in LESSONS_REST.items():
    all_lessons.setdefault(slug, []).extend(lessons)
  for slug, lessons in LESSONS_DEPTH.items():
    all_lessons.setdefault(slug, []).extend(lessons)
  for slug, lessons in LESSONS_ACADEMY.items():
    all_lessons.setdefault(slug, []).extend(lessons)
  lesson_count = 0
  for slug, lessons in all_lessons.items():
    topic = topics.get(slug)
    if not topic:
      continue
    for i, (title, body, points, level) in enumerate(lessons):
      if (topic["id"], title) in have_lessons:
        continue
      repo.add_lesson(conn, topic["id"], title, i, body, points, level)
      have_lessons.add((topic["id"], title))
      lesson_count += 1

  have_questions = {(r["topic_id"], r["prompt"]) for r in
                    conn.execute("SELECT topic_id, prompt FROM questions").fetchall()}
  question_count = 0
  for q in (QUESTIONS_NET + QUESTIONS_CORE + QUESTIONS_INTERVIEW
            + QUESTIONS_DEPTH + QUESTIONS_PORTS_ADVANCED + QUESTIONS_FORMATS):
    topic = topics.get(q["topic"])
    if not topic:
      continue
    if (topic["id"], q["prompt"]) in have_questions:
      continue
    repo.add_question(
      conn, topic["id"], q["qtype"], q["difficulty"], q["prompt"],
      q.get("options"), q["answer_key"], q.get("rubric"), q.get("explanation", ""),
      q.get("interview_role", ""), "seed", 1,
    )
    have_questions.add((topic["id"], q["prompt"]))
    question_count += 1

  for s in SCENARIOS:
    max_pts = sum(st.get("points", 1) for st in s["steps"])
    repo.upsert_scenario(conn, s["slug"], s["title"], s["category"], s["briefing"],
                         s["steps"], max_pts)

  for s in LABS:
    max_pts = sum(st.get("points", 1) for st in s["steps"])
    repo.upsert_scenario(conn, s["slug"], s["title"], s["category"], s["briefing"],
                         s["steps"], max_pts)

  for t in TRACKS:
    valid = [s for s in t["topics"] if s in topics]
    repo.upsert_track(conn, t["slug"], t["name"], t["vendor"], valid, t["description"])

  for slug, name, desc, xp in BADGE_DEFS:
    repo.upsert_badge(conn, slug, name, desc, xp)

  have_ports = {r["port"] for r in
                conn.execute("SELECT port FROM protocols").fetchall()}
  protocol_count = 0
  for p in PROTOCOLS:
    if p["port"] in have_ports:
      continue
    repo.upsert_protocol(conn, p)
    have_ports.add(p["port"])
    protocol_count += 1

  return {"topics": len(topics), "lessons_added": lesson_count,
          "questions_added": question_count, "scenarios": len(SCENARIOS),
          "tracks": len(TRACKS), "protocols_added": protocol_count,
          "protocols": len(PROTOCOLS), "labs": len(LABS)}


def seed() -> dict:
  """Load topics/lessons/questions/scenarios/tracks/badges. Safe to re-run:
  never duplicates, never wipes users."""
  init_db()
  conn = connect()
  try:
    return seed_conn(conn)
  finally:
    conn.close()


if __name__ == "__main__":
  print(seed())
