"""Auth primitives with zero third-party deps.

Passwords: PBKDF2-HMAC-SHA256, 210k iterations, per-user 128-bit salt.
Tokens: JWT HS256 (header.payload.signature, base64url, exp claim).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time

from .config import get_settings

_ITERATIONS = 210_000


def hash_password(password: str) -> str:
  if len(password.encode()) > 256:
    raise ValueError("password too long")
  salt = secrets.token_bytes(16)
  digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
  return f"pbkdf2${_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
  try:
    _, iters, salt_hex, hash_hex = stored.split("$", 3)
    salt = bytes.fromhex(salt_hex)
    expected = bytes.fromhex(hash_hex)
  except (ValueError, TypeError):
    return False
  digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, int(iters))
  return hmac.compare_digest(digest, expected)


def _b64(data: bytes) -> str:
  return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(data: str) -> bytes:
  return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))


def create_token(user_id: int, role: str = "learner", minutes: int | None = None) -> str:
  settings = get_settings()
  exp = int(time.time()) + 60 * (minutes if minutes is not None else settings.JWT_EXPIRE_MINUTES)
  header = _b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
  payload = _b64(json.dumps({"sub": user_id, "role": role, "exp": exp}).encode())
  sig = hmac.new(settings.JWT_SECRET.encode(), f"{header}.{payload}".encode(), hashlib.sha256).digest()
  return f"{header}.{payload}.{_b64(sig)}"


def decode_token(token: str) -> dict | None:
  settings = get_settings()
  try:
    header, payload, sig = token.split(".", 2)
    expected = hmac.new(
      settings.JWT_SECRET.encode(), f"{header}.{payload}".encode(), hashlib.sha256
    ).digest()
    if not hmac.compare_digest(_unb64(sig), expected):
      return None
    claims = json.loads(_unb64(payload))
  except (ValueError, TypeError, json.JSONDecodeError):
    return None
  if not isinstance(claims, dict) or int(claims.get("exp", 0)) < time.time():
    return None
  return claims
