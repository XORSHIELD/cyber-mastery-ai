"""AI tutor chat."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from ..database import get_db
from ..deps import get_current_user
from ..schemas import ChatIn, ChatOut
from ..services import tutor

router = APIRouter(tags=["tutor"])


@router.post("/tutor/chat", response_model=ChatOut)
def chat(body: ChatIn, user: dict = Depends(get_current_user),
         conn: sqlite3.Connection = Depends(get_db)):
  return tutor.respond(conn, user, body.message, body.topic_slug, body.exam_active,
                       body.history)
