"""Topics + lessons (public curriculum content)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from .. import repositories as repo
from ..database import get_db
from ..schemas import LessonOut, TopicOut

router = APIRouter(tags=["curriculum"])


@router.get("/topics", response_model=list[TopicOut])
def topics(conn: sqlite3.Connection = Depends(get_db)):
  counts = repo.topic_counts(conn)
  out = []
  for t in repo.list_topics(conn):
    c = counts.get(t["id"], {})
    out.append({**{k: t[k] for k in ("id", "slug", "title", "category", "description", "level")},
                "lesson_count": c.get("lessons", 0), "question_count": c.get("questions", 0)})
  return out


@router.get("/topics/{slug}")
def topic_detail(slug: str, conn: sqlite3.Connection = Depends(get_db)):
  topic = repo.get_topic_by_slug(conn, slug)
  if not topic:
    raise HTTPException(status_code=404, detail="Unknown topic")
  lessons = repo.list_lessons(conn, topic["id"])
  return {"topic": {k: topic[k] for k in
                    ("id", "slug", "title", "category", "description", "level")},
          "lessons": [{k: le[k] for k in
                       ("id", "topic_id", "title", "body_md", "key_points", "level")}
                      for le in lessons]}
