"""Certification prep tracks (original practice content)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException

from .. import repositories as repo
from ..database import get_db
from ..deps import get_current_user

router = APIRouter(tags=["tracks"])


@router.get("/tracks")
def list_tracks(conn: sqlite3.Connection = Depends(get_db)):
  return repo.list_tracks(conn)


@router.get("/tracks/{slug}")
def track_detail(slug: str, user: dict = Depends(get_current_user),
                 conn: sqlite3.Connection = Depends(get_db)):
  track = repo.get_track(conn, slug)
  if not track:
    raise HTTPException(status_code=404, detail="Unknown track")
  topics = [repo.get_topic_by_slug(conn, s) for s in track["topic_slugs"]]
  topics = [t for t in topics if t]
  prog = {p["topic_id"]: p for p in repo.list_progress(conn, user["id"])}
  items = []
  for t in topics:
    p = prog.get(t["id"], {})
    items.append({"slug": t["slug"], "title": t["title"],
                  "mastery": p.get("mastery", 0), "accuracy": p.get("accuracy", 0),
                  "seen": p.get("seen", 0)})
  avg = round(sum(i["mastery"] for i in items) / len(items), 1) if items else 0.0
  return {"track": track, "topics": items, "mastery_avg": avg,
          "mock_hint": "Generate a mock via /quiz/generate with track_slug, submit with mode=track."}
