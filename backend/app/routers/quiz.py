"""On-demand question generation for practice and exams."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from .. import repositories as repo
from ..database import get_db
from ..deps import get_current_user
from ..schemas import QuestionOut, QuizGenIn
from ..services import question_engine

router = APIRouter(tags=["quiz"])


@router.post("/quiz/generate", response_model=list[QuestionOut])
def generate(body: QuizGenIn, user: dict = Depends(get_current_user),
             conn: sqlite3.Connection = Depends(get_db)):
  topic_ids, slugs = None, {}
  if body.track_slug:
    track = repo.get_track(conn, body.track_slug)
    if not track:
      raise HTTPException(status_code=404, detail="Unknown track")
    wanted = track["topic_slugs"]
    topics = [t for t in repo.list_topics(conn) if t["slug"] in wanted]
    if not topics:
      raise HTTPException(status_code=404, detail="Track has no topics")
    topic_ids = [t["id"] for t in topics]
    slugs = {t["id"]: t["slug"] for t in topics}
  elif body.topic_slug:
    topic = repo.get_topic_by_slug(conn, body.topic_slug)
    if not topic:
      raise HTTPException(status_code=404, detail="Unknown topic")
    topic_ids = [topic["id"]]
    slugs = {topic["id"]: topic["slug"]}
  else:
    slugs = {t["id"]: t["slug"] for t in repo.list_topics(conn)}

  picked = question_engine.generate(
    conn, user["id"], topic_ids=topic_ids, difficulties=body.difficulty,
    qtypes=body.qtypes, count=body.count, include_revision=body.include_revision)
  if not picked:
    raise HTTPException(status_code=404, detail="No questions match those filters")
  return [question_engine.to_public(q, slugs.get(q["topic_id"], "")) for q in picked]
