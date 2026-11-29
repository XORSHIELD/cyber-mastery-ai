"""Registration, login, profile."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from .. import repositories as repo
from ..database import get_db, utcnow
from ..deps import get_current_user
from ..schemas import LoginIn, ProfileUpdateIn, RegisterIn, TokenOut, UserOut
from ..security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def _out(user: dict) -> dict:
  return {k: user[k] for k in
          ("id", "email", "display_name", "role", "level", "career_path", "xp", "streak_count")}


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, conn: sqlite3.Connection = Depends(get_db)):
  user = repo.create_user(conn, body.email, hash_password(body.password),
                          body.display_name or body.email.split("@")[0],
                          body.level, body.career_path)
  if not user:
    raise HTTPException(status_code=409, detail="Email already registered")
  repo.log_audit(conn, "register", body.email, user["id"])
  return {"access_token": create_token(user["id"], user["role"])}


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, conn: sqlite3.Connection = Depends(get_db)):
  user = repo.get_user_by_email(conn, body.email)
  if not user or not verify_password(body.password, user["password_hash"]):
    raise HTTPException(status_code=401, detail="Invalid email or password")
  repo.update_user(conn, user["id"], last_login=utcnow())
  repo.log_audit(conn, "login", body.email, user["id"])
  return {"access_token": create_token(user["id"], user["role"])}


@router.get("/me", response_model=UserOut)
def me(user: dict = Depends(get_current_user)):
  return _out(user)


@router.patch("/me", response_model=UserOut)
def update_me(body: ProfileUpdateIn, user: dict = Depends(get_current_user),
              conn: sqlite3.Connection = Depends(get_db)):
  patch = {k: v for k, v in body.model_dump().items() if v is not None}
  return _out(repo.update_user(conn, user["id"], **patch))


class PasswordChangeIn(BaseModel):
  current_password: str = Field(min_length=1, max_length=128)
  new_password: str = Field(min_length=8, max_length=128)


@router.post("/password")
def change_password(body: PasswordChangeIn, user: dict = Depends(get_current_user),
                    conn: sqlite3.Connection = Depends(get_db)):
  fresh = repo.get_user_by_id(conn, user["id"])
  if not fresh or not verify_password(body.current_password, fresh["password_hash"]):
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Current password is incorrect")
  repo.update_user(conn, user["id"], password_hash=hash_password(body.new_password))
  repo.log_audit(conn, "password.change", "", user["id"])
  return {"changed": True}


@router.delete("/me")
def delete_me(user: dict = Depends(get_current_user),
              conn: sqlite3.Connection = Depends(get_db)):
  repo.log_audit(conn, "user.delete", "", user["id"])
  repo.delete_user(conn, user["id"])
  return {"deleted": True}
