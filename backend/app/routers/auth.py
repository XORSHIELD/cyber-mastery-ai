"""Registration, login, profile, email verification."""
from __future__ import annotations

import secrets
import sqlite3
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from .. import repositories as repo
from ..config import get_settings
from ..database import get_db, utcnow
from ..deps import get_current_user
from ..schemas import LoginIn, ProfileUpdateIn, RegisterIn, RegisterOut, TokenOut, UserOut
from ..security import create_token, hash_password, verify_password
from ..services.mailer import MailError, send_code

router = APIRouter(prefix="/auth", tags=["auth"])


def _out(user: dict) -> dict:
  return {k: user[k] for k in
          ("id", "email", "display_name", "role", "level", "career_path", "xp", "streak_count")}


def _issue_code(conn, user: dict) -> dict:
  """Issue a code and try to deliver it.

  Returns {"delivery": "smtp"|"console"|"failed", "detail": str|None}.
  A failed SMTP send still leaves the code usable (and printed to the
  backend console) so the user is never locked out by a mail outage.
  """
  code = f"{secrets.randbelow(900000) + 100000:06d}"
  ttl = get_settings().VERIFY_TTL_MINUTES
  expires = (datetime.now(timezone.utc) + timedelta(minutes=ttl)).isoformat()
  repo.save_verification(conn, user["id"], hash_password(code), expires)
  try:
    return {"delivery": send_code(user["email"], code), "detail": None}
  except MailError as exc:
    print(f"[xorshield] email send failed, code for {user['email']}: {code} ({exc})",
          flush=True)
    return {"delivery": "failed", "detail": str(exc)}


@router.post("/register", response_model=RegisterOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, conn: sqlite3.Connection = Depends(get_db)):
  user = repo.create_user(conn, body.email, hash_password(body.password),
                          body.display_name or body.email.split("@")[0],
                          body.level, body.career_path)
  if not user:
    raise HTTPException(status_code=409, detail="Email already registered")
  repo.log_audit(conn, "register", body.email, user["id"])
  outcome = _issue_code(conn, user)
  return {"access_token": create_token(user["id"], user["role"]),
          "email_delivery": outcome["delivery"],
          "email_detail": outcome["detail"]}


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, conn: sqlite3.Connection = Depends(get_db)):
  user = repo.get_user_by_email(conn, body.email)
  if not user or not verify_password(body.password, user["password_hash"]):
    raise HTTPException(status_code=401, detail="Invalid email or password")
  if repo.get_verification(conn, user["id"]):
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Verify your email to continue")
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


class EmailIn(BaseModel):
  email: str


class VerifyIn(BaseModel):
  email: str
  code: str = Field(min_length=4, max_length=12)


@router.post("/verify")
def verify_email(body: VerifyIn, conn: sqlite3.Connection = Depends(get_db)):
  settings = get_settings()
  user = repo.get_user_by_email(conn, body.email)
  pending = repo.get_verification(conn, user["id"]) if user else None
  if not user or not pending:
    raise HTTPException(status_code=404, detail="No pending verification for this email")
  if pending["expires_at"] < utcnow():
    raise HTTPException(status_code=410, detail="Code expired — request a new one")
  if pending["attempts"] >= settings.VERIFY_MAX_ATTEMPTS:
    raise HTTPException(status_code=429, detail="Too many attempts — request a new code")
  if not verify_password(body.code.strip(), pending["code_hash"]):
    repo.bump_verification_attempts(conn, user["id"])
    raise HTTPException(status_code=400, detail="Incorrect code")
  repo.clear_verification(conn, user["id"])
  repo.log_audit(conn, "email.verify", body.email, user["id"])
  return {"verified": True, "access_token": create_token(user["id"], user["role"])}


@router.post("/resend")
def resend_code(body: EmailIn, conn: sqlite3.Connection = Depends(get_db)):
  user = repo.get_user_by_email(conn, body.email)
  if not user:
    raise HTTPException(status_code=404, detail="No account for this email")
  if not repo.get_verification(conn, user["id"]):
    return {"sent": True, "already_verified": True,
            "email_delivery": "none", "email_detail": None}
  outcome = _issue_code(conn, user)
  return {"sent": outcome["delivery"] != "failed",
          "already_verified": False,
          "email_delivery": outcome["delivery"],
          "email_detail": outcome["detail"]}
