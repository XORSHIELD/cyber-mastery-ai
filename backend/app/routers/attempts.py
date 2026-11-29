"""Answer submission, reports, history."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query

from .. import repositories as repo
from ..database import get_db
from ..deps import get_current_user
from ..schemas import AttemptReportOut, SubmitIn
from ..services import submission
from ..services.grading import correct_answer_text

router = APIRouter(tags=["attempts"])


@router.post("/attempts/submit", response_model=AttemptReportOut)
def submit(body: SubmitIn, user: dict = Depends(get_current_user),
           conn: sqlite3.Connection = Depends(get_db),
           llm_assist: bool = Query(default=False)):
  topic_id = None
  if body.topic_slug:
    topic = repo.get_topic_by_slug(conn, body.topic_slug)
    if not topic:
      raise HTTPException(status_code=404, detail="Unknown topic")
    topic_id = topic["id"]
  report = submission.submit(
    conn, user, body.mode, body.title, topic_id,
    [a.model_dump() for a in body.answers], body.duration_seconds, body.meta,
    llm_assist=llm_assist)
  repo.log_audit(conn, "submit", f"{body.mode} {report['score_pct']}%", user["id"])
  return report


@router.get("/attempts")
def history(mode: str | None = None, limit: int = 50,
            user: dict = Depends(get_current_user),
            conn: sqlite3.Connection = Depends(get_db)):
  return repo.list_attempts(conn, user["id"], mode, min(limit, 100))


@router.get("/attempts/{attempt_id}")
def attempt_detail(attempt_id: int, user: dict = Depends(get_current_user),
                   conn: sqlite3.Connection = Depends(get_db)):
  attempt = repo.get_attempt(conn, attempt_id)
  if not attempt or (attempt["user_id"] != user["id"] and user["role"] != "admin"):
    raise HTTPException(status_code=404, detail="Attempt not found")
  items = []
  for a in repo.get_answers(conn, attempt_id):
    q = repo.get_question(conn, a["question_id"]) or {}
    items.append({**a, "prompt": q.get("prompt", ""), "qtype": q.get("qtype", ""),
                  "options": q.get("options"),
                  "explanation": q.get("explanation", "") if q else "",
                  "correct_answer": correct_answer_text(q) if q else ""})
  return {"attempt": attempt, "answers": items,
          "ai_feedback": repo.list_ai_feedback(conn, attempt_id)}
