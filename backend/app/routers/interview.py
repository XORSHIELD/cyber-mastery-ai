"""Interview coach: role-based question flows (written or spoken)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .. import repositories as repo
from ..database import get_db
from ..deps import get_current_user
from ..services import interview as interview_svc
from ..services import question_engine

router = APIRouter(tags=["interview"])

ROLES = [
  ("junior-analyst", "Junior Cybersecurity Analyst"),
  ("soc-analyst", "SOC Analyst"),
  ("secops-analyst", "Security Operations Analyst"),
  ("cloud-security-engineer", "Cloud Security Engineer"),
  ("pentester", "Penetration Tester"),
  ("grc-analyst", "GRC Analyst"),
  ("security-engineer", "Security Engineer"),
]


class InterviewGenIn(BaseModel):
  role: str
  count: int = Field(default=5, ge=1, le=10)


class FollowupIn(BaseModel):
  question_id: int
  response: str = Field(default="", max_length=8000)
  covered_labels: list[str] = Field(default_factory=list, max_length=20)


@router.get("/interview/roles")
def roles():
  return [{"slug": s, "title": t} for s, t in ROLES]


@router.post("/interview/generate")
def generate(body: InterviewGenIn, user: dict = Depends(get_current_user),
             conn: sqlite3.Connection = Depends(get_db)):
  if body.role not in {s for s, _ in ROLES}:
    raise HTTPException(status_code=404, detail="Unknown role")
  pool = repo.query_questions(conn, qtypes=["interview"], interview_role=body.role, limit=50)
  if not pool:
    raise HTTPException(status_code=404, detail="No questions for that role yet")
  slugs = {t["id"]: t["slug"] for t in repo.list_topics(conn)}
  recent = set(repo.recent_question_ids(conn, user["id"], limit=200))
  fresh = [q for q in pool if q["id"] not in recent] or pool
  picked = (fresh + pool)[: body.count]
  seen, out = set(), []
  for q in picked:
    if q["id"] in seen:
      continue
    seen.add(q["id"])
    out.append(question_engine.to_public(q, slugs.get(q["topic_id"], "")))
  return {"role": body.role, "questions": out, "answer_hint": "Submit one answer at a time via /attempts/submit with mode=interview for per-question feedback."}


@router.post("/interview/followup")
def followup(body: FollowupIn, user: dict = Depends(get_current_user),
             conn: sqlite3.Connection = Depends(get_db)):
  out = interview_svc.followup(conn, body.question_id, body.response,
                               body.covered_labels)
  if out is None:
    raise HTTPException(status_code=404, detail="Question not found or has no rubric")
  return out
