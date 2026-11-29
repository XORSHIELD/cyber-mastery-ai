"""XP, levels, streaks, badges."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from .. import repositories as repo
from ..database import get_db, rows_to_dicts
from ..deps import get_current_user

router = APIRouter(tags=["gamification"])


@router.get("/gamification")
def status(user: dict = Depends(get_current_user),
           conn: sqlite3.Connection = Depends(get_db)):
  earned = {b["slug"] for b in repo.user_badges(conn, user["id"])}
  all_badges = rows_to_dicts(conn.execute("SELECT * FROM badges ORDER BY id").fetchall())
  for b in all_badges:
    b["earned"] = b["slug"] in earned
  return {"xp": user["xp"], "level_number": user["xp"] // 100 + 1,
          "streak_count": user["streak_count"], "badges": all_badges,
          "totals": repo.user_totals(conn, user["id"])}
