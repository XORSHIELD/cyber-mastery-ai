"""Practical simulations: decision steps graded with debriefs."""
from __future__ import annotations

import sqlite3
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .. import repositories as repo
from ..database import get_db
from ..deps import get_current_user
from ..services import academy_prog, gamification, grading
from ..services.grading import normalize

router = APIRouter(tags=["sims"])


class SimAnswerIn(BaseModel):
  index: int = Field(ge=0)
  response: str = Field(default="", max_length=4000)


class SimSubmitIn(BaseModel):
  answers: list[SimAnswerIn] = Field(min_length=1, max_length=20)
  duration_seconds: int = Field(default=0, ge=0, le=86400)


def _public_step(i: int, step: dict) -> dict:
  return {"index": i, "prompt": step["prompt"],
          "artifact_md": step.get("artifact_md", ""),
          "options": step.get("options"),
          "type": step.get("type", "choice"),
          "points": step.get("points", 1)}


@router.get("/sims")
def list_sims(conn: sqlite3.Connection = Depends(get_db)):
  return [{"slug": s["slug"], "title": s["title"], "category": s["category"],
           "briefing": s["briefing"][:220], "steps": len(s["steps"]),
           "max_points": s["max_points"]} for s in repo.list_scenarios(conn)]


@router.get("/sims/{slug}")
def sim_detail(slug: str, conn: sqlite3.Connection = Depends(get_db)):
  sim = repo.get_scenario(conn, slug)
  if not sim:
    raise HTTPException(status_code=404, detail="Unknown simulation")
  return {"slug": sim["slug"], "title": sim["title"], "category": sim["category"],
          "briefing": sim["briefing"], "max_points": sim["max_points"],
          "steps": [_public_step(i, st) for i, st in enumerate(sim["steps"])]}


@router.post("/sims/{slug}/submit")
def sim_submit(slug: str, body: SimSubmitIn, user: dict = Depends(get_current_user),
               conn: sqlite3.Connection = Depends(get_db)):
  sim = repo.get_scenario(conn, slug)
  if not sim:
    raise HTTPException(status_code=404, detail="Unknown simulation")
  steps = sim["steps"]
  graded, earned = [], 0.0
  for item in body.answers:
    if item.index >= len(steps):
      continue
    step = steps[item.index]
    max_pts = float(step.get("points", 1))
    if step.get("type") == "text":
      hit = any(normalize(a) in normalize(item.response)
                for a in step.get("accept", []) if normalize(a))
      pts = max_pts if hit else 0.0
      fb = "Correct call." if hit else "Not the key action — see the debrief."
    else:
      correct = step.get("correct_index", -1)
      options = step.get("options", [])
      r = normalize(item.response)
      try:
        chosen = int(r)
      except ValueError:
        chosen = next((i for i, o in enumerate(options) if normalize(o) == r), -1)
      pts = max_pts if chosen == correct else 0.0
      fb = "Correct call." if chosen == correct else \
          f"Best answer was: {options[correct] if 0 <= correct < len(options) else 'see debrief'}."
    earned += pts
    graded.append({"index": item.index, "response": item.response, "points": pts,
                   "max_points": max_pts, "correct": pts >= max_pts,
                   "feedback": fb, "debrief": step.get("debrief", "")})
  max_total = sim["max_points"] or sum(g["max_points"] for g in graded) or 1.0
  pct = round(earned / max_total * 100, 1)
  attempt = repo.create_attempt(conn, user["id"], "sim", sim["title"], None,
                                {"scenario": slug})
  repo.finalize_attempt(conn, attempt["id"], len(graded), round(earned, 2), pct,
                        grading.band_for(pct), body.duration_seconds)
  xp = gamification.xp_for_attempt(pct, "sim", len(graded))
  today = date.today().isoformat()
  streak = gamification.update_streak(user, today)
  user = repo.update_user(conn, user["id"], xp=int(user["xp"]) + xp,
                          streak_count=streak, streak_last_date=today)
  totals = repo.user_totals(conn, user["id"])
  badges = gamification.check_badges(conn, user, totals,
                                     repo.list_progress(conn, user["id"]), None)
  badges += academy_prog.check_academy_badges(conn, user)
  return {"attempt_id": attempt["id"], "score_pct": pct,
          "band": grading.band_for(pct), "points": round(earned, 2),
          "max_points": max_total, "steps": graded, "xp_earned": xp,
          "badges_earned": badges}
