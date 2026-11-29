"""Dashboard + analytics data."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from .. import repositories as repo
from ..database import get_db
from ..deps import get_current_user
from ..services import adaptive, gamification

router = APIRouter(tags=["progress"])


class MonthlyOut(BaseModel):
  month: str
  attempts: int
  questions: int
  avg_score: float
  xp_earned: int
  active_days: int
  weak: list[dict]
  strong: list[dict]


@router.get("/progress/monthly", response_model=MonthlyOut)
def monthly(month: str | None = None, user: dict = Depends(get_current_user),
            conn: sqlite3.Connection = Depends(get_db)):
  try:
    return adaptive.monthly_report(conn, user["id"], month)
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc))


@router.get("/progress/overview")
def overview(user: dict = Depends(get_current_user),
             conn: sqlite3.Connection = Depends(get_db)):
  totals = repo.user_totals(conn, user["id"])
  rows = repo.list_progress(conn, user["id"])
  weak = sorted([r for r in rows if r["weak"]], key=lambda r: r["accuracy"])[:5]
  strong = sorted([r for r in rows if r["seen"] >= 3], key=lambda r: r["mastery"],
                  reverse=True)[:5]
  recent = repo.list_attempts(conn, user["id"], limit=8)
  history = [{"date": (a["created_at"] or "")[:10], "score_pct": a["score_pct"],
              "mode": a["mode"]}
             for a in reversed(repo.list_attempts(conn, user["id"], limit=30))]
  badges = repo.user_badges(conn, user["id"])
  mastery_avg = round(sum(r["mastery"] for r in rows) / len(rows), 1) if rows else 0.0
  by_category: dict[str, dict] = {}
  for r in rows:
    cat = by_category.setdefault(r["topic_category"], {"topics": 0, "mastery": 0.0})
    cat["topics"] += 1
    cat["mastery"] += r["mastery"]
  for cat in by_category.values():
    cat["mastery"] = round(cat["mastery"] / cat["topics"], 1)
  xp_level, xp_title = gamification.xp_level(int(user.get("xp", 0)))
  return {
    "user": {**{k: user[k] for k in ("display_name", "level", "career_path", "xp",
                                     "streak_count")},
             "xp_level": xp_level, "xp_title": xp_title},
    "totals": totals, "mastery_avg": mastery_avg, "by_category": by_category,
    "weak": [{"slug": r["topic_slug"], "title": r["topic_title"], "accuracy": r["accuracy"],
              "mastery": r["mastery"], "seen": r["seen"]} for r in weak],
    "strong": [{"slug": r["topic_slug"], "title": r["topic_title"], "accuracy": r["accuracy"],
                "mastery": r["mastery"], "seen": r["seen"]} for r in strong],
    "topics": [{"slug": r["topic_slug"], "title": r["topic_title"], "category": r["topic_category"],
                "accuracy": r["accuracy"], "mastery": r["mastery"], "seen": r["seen"],
                "weak": bool(r["weak"]), "next_review": r["next_review"]} for r in rows],
    "recent_attempts": recent, "badges": badges,
    "score_history": history,
    "recommendations": adaptive.recommendations(conn, user["id"]),
  }
