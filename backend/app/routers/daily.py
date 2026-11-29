"""Daily + weekly challenges."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from ..database import get_db
from ..deps import get_current_user
from ..services import daily
from ..services import weekly as weekly_svc

router = APIRouter(tags=["daily"])


@router.get("/daily")
def today(user: dict = Depends(get_current_user),
          conn: sqlite3.Connection = Depends(get_db)):
  pack = daily.build_daily(conn, user["id"])
  pack["submit_hint"] = "Submit via /attempts/submit with mode=daily and meta.day."
  return pack


@router.get("/weekly")
def weekly(user: dict = Depends(get_current_user),
           conn: sqlite3.Connection = Depends(get_db)):
  pack = weekly_svc.build_weekly(conn, user["id"])
  pack["submit_hint"] = "Submit via /attempts/submit with mode=weekly and meta.week."
  return pack
