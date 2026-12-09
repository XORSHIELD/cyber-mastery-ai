"""Port & Protocol Mastery Academy: curriculum map + protocol KB (public)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query

from .. import repositories as repo
from ..database import get_db
from ..deps import get_current_user
from ..schemas import (AcademyExamGenIn, AcademyExamStatus, AcademyLevelOut,
                       AcademyRankOut, AcademyReportOut, CertificateOut,
                       FlashcardOut, FlashReviewIn, FlashReviewOut,
                       FlashScheduleOut, LeaderboardMeOut, LeaderboardOut,
                       ProtocolOut, QuestionOut)
from ..seed.academy import ACADEMY_LEVELS
from ..services import academy_prog, question_engine

router = APIRouter(tags=["academy"])


@router.get("/academy/curriculum", response_model=list[AcademyLevelOut])
def curriculum(conn: sqlite3.Connection = Depends(get_db)):
  by_slug = {t["slug"]: t for t in repo.list_topics(conn)}
  out = []
  for level, title, desc, slugs in ACADEMY_LEVELS:
    topics = [{"slug": s, "title": by_slug[s]["title"],
               "description": by_slug[s].get("description", ""),
               "level": by_slug[s].get("level", "beginner")}
              for s in slugs if s in by_slug]
    out.append({"level": level, "title": title, "description": desc,
                "topics": topics})
  return out


@router.get("/academy/protocols", response_model=list[ProtocolOut])
def protocols(category: str | None = Query(default=None),
              transport: str | None = Query(default=None),
              risk: str | None = Query(default=None),
              q: str | None = Query(default=None, max_length=60),
              conn: sqlite3.Connection = Depends(get_db)):
  return repo.list_protocols(conn, category=category, transport=transport,
                             risk=risk, q=q)


@router.get("/academy/protocols/{port}", response_model=ProtocolOut)
def protocol_detail(port: int, conn: sqlite3.Connection = Depends(get_db)):
  row = repo.get_protocol_by_port(conn, port)
  if not row:
    raise HTTPException(status_code=404, detail="Unknown protocol port")
  return row


@router.get("/academy/rank", response_model=AcademyRankOut)
def my_rank(user: dict = Depends(get_current_user),
            conn: sqlite3.Connection = Depends(get_db)):
  mastery = academy_prog.academy_mastery(conn, user["id"])
  return {"mastery": mastery, **academy_prog.academy_rank(mastery)}


@router.get("/academy/leaderboard", response_model=LeaderboardOut)
def board(scope: str = Query(default="global"),
          limit: int = Query(default=50, ge=1, le=100),
          conn: sqlite3.Connection = Depends(get_db)):
  if scope not in {"global", "weekly", "monthly"}:
    raise HTTPException(status_code=400, detail="Unknown scope")
  return academy_prog.leaderboard(conn, scope=scope, limit=limit)


@router.get("/academy/leaderboard/me", response_model=LeaderboardMeOut)
def my_position(scope: str = Query(default="global"),
                user: dict = Depends(get_current_user),
                conn: sqlite3.Connection = Depends(get_db)):
  if scope not in {"global", "weekly", "monthly"}:
    raise HTTPException(status_code=400, detail="Unknown scope")
  return academy_prog.user_position(conn, user["id"], scope=scope)


@router.get("/academy/flashcards", response_model=list[FlashcardOut])
def flashcards(count: int = Query(default=12, ge=1, le=50),
               user: dict = Depends(get_current_user),
               conn: sqlite3.Connection = Depends(get_db)):
  return academy_prog.flash_deck(conn, user["id"], count=count)


@router.get("/academy/schedule", response_model=FlashScheduleOut)
def revision_schedule(user: dict = Depends(get_current_user),
                      conn: sqlite3.Connection = Depends(get_db)):
  return academy_prog.flash_schedule(conn, user["id"])


@router.post("/academy/flashcards/review", response_model=FlashReviewOut)
def review_flashcard(body: FlashReviewIn,
                     user: dict = Depends(get_current_user),
                     conn: sqlite3.Connection = Depends(get_db)):
  if not repo.get_protocol_by_port(conn, body.port):
    raise HTTPException(status_code=404, detail="Unknown protocol port")
  try:
    return academy_prog.flash_review(conn, user, body.port, body.result)
  except ValueError:
    raise HTTPException(status_code=400, detail="Unknown result")


@router.get("/academy/labs")
def labs(conn: sqlite3.Connection = Depends(get_db)):
  return academy_prog.lab_summaries(conn)


@router.get("/academy/exams", response_model=list[AcademyExamStatus])
def exams(user: dict = Depends(get_current_user),
          conn: sqlite3.Connection = Depends(get_db)):
  return academy_prog.exam_status(conn, user["id"])


@router.post("/academy/exams/generate", response_model=list[QuestionOut])
def generate_exam(body: AcademyExamGenIn,
                  user: dict = Depends(get_current_user),
                  conn: sqlite3.Connection = Depends(get_db)):
  try:
    _, topic_ids = academy_prog.level_topic_ids(conn, body.level)
  except ValueError:
    raise HTTPException(status_code=404, detail="Unknown academy level")
  if not topic_ids:
    raise HTTPException(status_code=404, detail="Level has no topics")
  slugs = {t["id"]: t["slug"] for t in repo.list_topics(conn)}
  picked = question_engine.generate(
    conn, user["id"], topic_ids=topic_ids, count=body.count)
  if not picked:
    raise HTTPException(status_code=404, detail="No questions for this level")
  return [question_engine.to_public(q, slugs.get(q["topic_id"], ""))
          for q in picked]


@router.get("/academy/certificates", response_model=list[CertificateOut])
def my_certificates(user: dict = Depends(get_current_user),
                    conn: sqlite3.Connection = Depends(get_db)):
  return [{**c, "display_name": user.get("display_name", "")}
          for c in repo.list_certificates(conn, user["id"])]


@router.get("/academy/certificates/verify/{code}", response_model=CertificateOut)
def verify_certificate(code: str, conn: sqlite3.Connection = Depends(get_db)):
  row = repo.get_certificate_by_verify(conn, code)
  if not row:
    raise HTTPException(status_code=404, detail="Unknown certificate")
  return {"level": row["level"], "verify_id": row["verify_id"],
          "score_pct": row["score_pct"], "issued_at": row["issued_at"],
          "display_name": row.get("display_name", "")}


@router.get("/academy/report", response_model=AcademyReportOut)
def report(user: dict = Depends(get_current_user),
           conn: sqlite3.Connection = Depends(get_db)):
  return academy_prog.academy_report(conn, user["id"])
