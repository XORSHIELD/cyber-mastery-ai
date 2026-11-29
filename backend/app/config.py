"""Central settings. Everything is env-driven; offline-friendly defaults.

Required env for core use: none. Optional:
  OPENAI_API_KEY  -> enables the live LLM tutor/grading provider
  DATABASE_URL    -> switch from local SQLite to Postgres/Supabase
Production (ENV=prod): JWT_SECRET must be a strong value or boot refuses.
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent

DEV_JWT_SECRET = "dev-secret-change-me"


def _parse_dotenv(text: str) -> dict[str, str]:
  values: dict[str, str] = {}
  for line in text.splitlines():
    line = line.strip()
    if not line or line.startswith("#") or "=" not in line:
      continue
    key, _, value = line.partition("=")
    key, value = key.strip(), value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
      value = value[1:-1]
    if key:
      values[key] = value
  return values


def _load_dotenv(paths: list[Path] | None = None) -> None:
  """Load backend/.env then root .env; real environment always wins."""
  for path in paths if paths is not None else [BACKEND_DIR / ".env",
                                               BACKEND_DIR.parent / ".env"]:
    try:
      text = path.read_text(encoding="utf-8")
    except OSError:
      continue
    for key, value in _parse_dotenv(text).items():
      os.environ.setdefault(key, value)


_load_dotenv()


def _get(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


class Settings:
    def __init__(self) -> None:
        self.ENV: str = _get("ENV", _get("APP_ENV", "dev")).lower() or "dev"
        self.DATABASE_URL: str = _get(
            "DATABASE_URL", f"sqlite:///{(BACKEND_DIR / 'xorshield.db').as_posix()}"
        )
        self.JWT_SECRET: str = _get("JWT_SECRET", DEV_JWT_SECRET)
        self.JWT_EXPIRE_MINUTES: int = int(_get("JWT_EXPIRE_MINUTES", "1440") or 1440)
        self.JWT_ALGORITHM: str = "HS256"

        self.OPENAI_API_KEY: str = _get("OPENAI_API_KEY", "")
        self.OPENAI_MODEL: str = _get("OPENAI_MODEL", "gpt-4o-mini")
        self.OPENAI_BASE_URL: str = _get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.STT_PROVIDER: str = _get("STT_PROVIDER", "")
        self.TTS_PROVIDER: str = _get("TTS_PROVIDER", "")
        self.SMTP_HOST: str = _get("SMTP_HOST", "")
        self.SMTP_PORT: int = int(_get("SMTP_PORT", "587") or 587)
        self.SMTP_USER: str = _get("SMTP_USER", "")
        self.SMTP_PASSWORD: str = _get("SMTP_PASSWORD", "")
        self.SMTP_FROM: str = _get("SMTP_FROM", "XORSHIELD <noreply@xorshield.local>")
        self.VERIFY_TTL_MINUTES: int = int(_get("VERIFY_TTL_MINUTES", "10") or 10)
        self.VERIFY_MAX_ATTEMPTS: int = int(_get("VERIFY_MAX_ATTEMPTS", "5") or 5)

        self.CORS_ORIGINS: list[str] = [
            o.strip() for o in _get("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()
        ]
        self.validate()

    @property
    def is_prod(self) -> bool:
        return self.ENV in ("prod", "production")

    @property
    def llm_configured(self) -> bool:
        return bool(self.OPENAI_API_KEY)

    def validate(self) -> None:
        scheme = self.DATABASE_URL.split(":", 1)[0].lower().split("+", 1)[0]
        if scheme not in ("sqlite", "postgresql", "postgres"):
            raise RuntimeError(
                f"Unsupported DATABASE_URL scheme {scheme!r}: use "
                "sqlite:///path.db, postgresql://... or postgres://... "
                "(a +psycopg/+psycopg2 driver suffix is accepted and ignored)."
            )
        if self.is_prod:
            if not self.JWT_SECRET or self.JWT_SECRET == DEV_JWT_SECRET:
                raise RuntimeError(
                    "Refusing to boot in production with the dev JWT_SECRET. "
                    "Set JWT_SECRET to a long random value "
                    "(python -c \"import secrets; print(secrets.token_hex(32))\")."
                )
            if len(self.JWT_SECRET) < 32:
                raise RuntimeError("JWT_SECRET must be at least 32 characters in production.")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
