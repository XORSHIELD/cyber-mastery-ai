"""FastAPI dependencies: current user + admin guard."""
from __future__ import annotations

import sqlite3

from fastapi import Depends, Header, HTTPException, status

from . import repositories as repo
from .database import get_db
from .security import decode_token


def _unauthorized(detail: str = "Not authenticated") -> HTTPException:
  return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)


def get_current_user(
  authorization: str | None = Header(default=None),
  conn: sqlite3.Connection = Depends(get_db),
) -> dict:
  if not authorization or not authorization.lower().startswith("bearer "):
    raise _unauthorized()
  claims = decode_token(authorization.split(" ", 1)[1].strip())
  if not claims:
    raise _unauthorized("Invalid or expired token")
  user = repo.get_user_by_id(conn, int(claims["sub"]))
  if not user:
    raise _unauthorized("User no longer exists")
  if repo.get_verification(conn, user["id"]):
    raise _unauthorized("Verify your email to continue")
  return user


def require_admin(user: dict = Depends(get_current_user)) -> dict:
  if user.get("role") != "admin":
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
  return user
