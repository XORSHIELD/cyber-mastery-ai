"""Data layer: stdlib sqlite3 for local dev, psycopg (v3) for Postgres.

Repositories write portable SQL and this module absorbs the dialect gaps:

* placeholders are always ``?`` here; the Postgres path rewrites them to
  ``%s`` (never put a literal ``?`` or ``%`` inside a SQL string).
* new row ids come from ``INSERT ... RETURNING id`` (supported by both
  engines), never from ``cursor.lastrowid``.
* conflicts use ``ON CONFLICT ... DO (UPDATE|NOTHING)`` (both engines),
  never ``INSERT OR IGNORE``.
* JSON columns stay TEXT with :func:`jdumps`/:func:`jloads` on both engines.
* every table with an auto id uses ``INTEGER PRIMARY KEY AUTOINCREMENT`` in
  :data:`SCHEMA`; the Postgres DDL is derived mechanically (identity column).

Postgres needs the optional ``psycopg[binary]`` package; plain sqlite dev
installs nothing beyond the standard library.
"""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path

from .config import BACKEND_DIR, get_settings

RATE_HITS_DDL = """
CREATE TABLE IF NOT EXISTS rate_hits (
  ip TEXT NOT NULL,
  bucket TEXT NOT NULL,
  window_start REAL NOT NULL DEFAULT 0,
  count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (ip, bucket)
);
"""

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  display_name TEXT NOT NULL DEFAULT '',
  role TEXT NOT NULL DEFAULT 'learner',
  level TEXT NOT NULL DEFAULT 'beginner',
  career_path TEXT NOT NULL DEFAULT '',
  xp INTEGER NOT NULL DEFAULT 0,
  streak_count INTEGER NOT NULL DEFAULT 0,
  streak_last_date TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  last_login TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS topics (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  ord INTEGER NOT NULL DEFAULT 0,
  level TEXT NOT NULL DEFAULT 'beginner'
);
CREATE TABLE IF NOT EXISTS lessons (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  ord INTEGER NOT NULL DEFAULT 0,
  body_md TEXT NOT NULL DEFAULT '',
  key_points TEXT NOT NULL DEFAULT '[]',
  level TEXT NOT NULL DEFAULT 'beginner'
);
CREATE TABLE IF NOT EXISTS questions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
  qtype TEXT NOT NULL,
  difficulty INTEGER NOT NULL DEFAULT 1,
  prompt TEXT NOT NULL,
  options TEXT NOT NULL DEFAULT 'null',
  answer_key TEXT NOT NULL,
  rubric TEXT NOT NULL DEFAULT 'null',
  explanation TEXT NOT NULL DEFAULT '',
  interview_role TEXT NOT NULL DEFAULT '',
  source TEXT NOT NULL DEFAULT 'seed',
  validated INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  mode TEXT NOT NULL,
  title TEXT NOT NULL DEFAULT '',
  topic_id INTEGER REFERENCES topics(id) ON DELETE SET NULL,
  num_questions INTEGER NOT NULL DEFAULT 0,
  correct_count REAL NOT NULL DEFAULT 0,
  score_pct REAL NOT NULL DEFAULT 0,
  band TEXT NOT NULL DEFAULT '',
  duration_seconds INTEGER NOT NULL DEFAULT 0,
  meta TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS answers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  user_response TEXT NOT NULL DEFAULT '',
  points REAL NOT NULL DEFAULT 0,
  max_points REAL NOT NULL DEFAULT 1,
  correct INTEGER NOT NULL DEFAULT 0,
  feedback TEXT NOT NULL DEFAULT '',
  rubric_scores TEXT NOT NULL DEFAULT 'null',
  time_seconds INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS progress (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
  seen INTEGER NOT NULL DEFAULT 0,
  correct REAL NOT NULL DEFAULT 0,
  accuracy REAL NOT NULL DEFAULT 0,
  mastery REAL NOT NULL DEFAULT 0,
  weak INTEGER NOT NULL DEFAULT 0,
  next_review TEXT NOT NULL DEFAULT '',
  last_practiced TEXT NOT NULL DEFAULT '',
  misses INTEGER NOT NULL DEFAULT 0,
  formats_seen TEXT NOT NULL DEFAULT '[]',
  PRIMARY KEY (user_id, topic_id)
);
CREATE TABLE IF NOT EXISTS badges (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  xp_reward INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS user_badges (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  badge_id INTEGER NOT NULL REFERENCES badges(id) ON DELETE CASCADE,
  earned_at TEXT NOT NULL,
  PRIMARY KEY (user_id, badge_id)
);
CREATE TABLE IF NOT EXISTS daily_completion (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  day TEXT NOT NULL,
  attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  xp_earned INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (user_id, day)
);
CREATE TABLE IF NOT EXISTS scenarios (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  category TEXT NOT NULL DEFAULT '',
  briefing TEXT NOT NULL DEFAULT '',
  steps TEXT NOT NULL DEFAULT '[]',
  max_points REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS tracks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  vendor TEXT NOT NULL DEFAULT '',
  topic_slugs TEXT NOT NULL DEFAULT '[]',
  description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS transcripts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  attempt_id INTEGER REFERENCES attempts(id) ON DELETE SET NULL,
  kind TEXT NOT NULL DEFAULT 'answer',
  text TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  action TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_questions_topic ON questions(topic_id);
CREATE INDEX IF NOT EXISTS idx_attempts_user ON attempts(user_id);
CREATE INDEX IF NOT EXISTS idx_answers_attempt ON answers(attempt_id);
CREATE INDEX IF NOT EXISTS idx_lessons_topic ON lessons(topic_id);
CREATE INDEX IF NOT EXISTS idx_progress_user ON progress(user_id);
CREATE TABLE IF NOT EXISTS email_verifications (
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  code_hash TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS app_settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS ai_feedback (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  provider TEXT NOT NULL DEFAULT 'openai',
  points REAL NOT NULL DEFAULT 0,
  agree INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS protocols (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  port INTEGER UNIQUE NOT NULL,
  service TEXT NOT NULL,
  full_name TEXT NOT NULL DEFAULT '',
  transport TEXT NOT NULL DEFAULT 'TCP',
  category TEXT NOT NULL DEFAULT '',
  purpose TEXT NOT NULL DEFAULT '',
  how_it_works TEXT NOT NULL DEFAULT '',
  apps TEXT NOT NULL DEFAULT '[]',
  security TEXT NOT NULL DEFAULT '',
  vulns TEXT NOT NULL DEFAULT '',
  nmap TEXT NOT NULL DEFAULT '',
  wireshark TEXT NOT NULL DEFAULT '',
  hardening TEXT NOT NULL DEFAULT '',
  scenario TEXT NOT NULL DEFAULT '',
  memory_trick TEXT NOT NULL DEFAULT '',
  risk TEXT NOT NULL DEFAULT 'medium',
  port_note TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS flash_reviews (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  port INTEGER NOT NULL,
  box INTEGER NOT NULL DEFAULT 0,
  next_review TEXT NOT NULL DEFAULT '',
  last_result TEXT NOT NULL DEFAULT '',
  last_review TEXT NOT NULL DEFAULT '',
  reviews INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (user_id, port)
);
CREATE TABLE IF NOT EXISTS certificates (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  level INTEGER NOT NULL,
  verify_id TEXT UNIQUE NOT NULL,
  score_pct REAL NOT NULL DEFAULT 0,
  attempt_id INTEGER REFERENCES attempts(id) ON DELETE SET NULL,
  issued_at TEXT NOT NULL,
  UNIQUE (user_id, level)
);
""" + RATE_HITS_DDL

_SQLITE_AUTOINC = "INTEGER PRIMARY KEY AUTOINCREMENT"
_PG_IDENTITY = "INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY"


def pg_schema() -> str:
    """Postgres DDL derived from :data:`SCHEMA` (single source of truth)."""
    return SCHEMA.replace(_SQLITE_AUTOINC, _PG_IDENTITY)


def _split_statements(ddl: str) -> list[str]:
    return [s.strip() for s in ddl.split(";") if s.strip()]


def parse_database_url(url: str) -> tuple[str, str]:
    """Return ("sqlite", path) or ("postgres", conninfo) for a DATABASE_URL.

    Accepted Postgres forms: ``postgresql://``, ``postgres://``, plus an
    optional ``+psycopg``/``+psycopg2`` driver suffix (accepted, ignored).
    """
    scheme, _, rest = url.partition(":")
    base = scheme.lower().split("+", 1)[0]
    if base == "sqlite":
        raw = url[len("sqlite:///"):] if url.startswith("sqlite:///") else rest
        p = Path(raw)
        if not p.is_absolute():
            p = BACKEND_DIR / p
        return "sqlite", str(p)
    if base in ("postgresql", "postgres"):
        return "postgres", f"{base}:{rest}"
    raise RuntimeError(
        f"Unsupported DATABASE_URL scheme {scheme!r}: use sqlite:///path.db "
        "or postgresql://user:password@host:port/dbname."
    )


def translate_placeholders(sql: str) -> str:
    """Rewrite ``?`` placeholders to ``%s``, skipping quoted literals."""
    out: list[str] = []
    i, n = 0, len(sql)
    quote: str | None = None
    while i < n:
        ch = sql[i]
        if quote is not None:
            out.append(ch)
            if ch == quote:
                if i + 1 < n and sql[i + 1] == quote:  # '' escaped quote
                    out.append(sql[i + 1])
                    i += 1
                else:
                    quote = None
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            j = sql.find("\n", i)
            j = n if j == -1 else j
            out.append(sql[i:j])
            i = j
            continue
        if ch == "?":
            out.append("%s")
        else:
            out.append(ch)
        i += 1
    return "".join(out)


try:  # optional Postgres driver (prod/Docker only)
    import psycopg  # type: ignore[import-not-found]

    _PG_ERRORS: tuple[type[BaseException], ...] = (psycopg.IntegrityError,)
except ImportError:  # pragma: no cover - sqlite dev path
    psycopg = None  # type: ignore[assignment]
    _PG_ERRORS = ()

#: Unique-violation error across both engines; ``except IntegrityError`` works
#: for sqlite today and Postgres in production.
IntegrityError: tuple[type[BaseException], ...] = (sqlite3.IntegrityError,) + _PG_ERRORS


class _PgConn:
    """Thin psycopg wrapper speaking the sqlite3 subset repositories use."""

    def __init__(self, conn) -> None:
        self._conn = conn

    def execute(self, sql: str, params=None):
        return self._conn.execute(translate_placeholders(sql), params or ())

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()

    def close(self) -> None:
        self._conn.close()


def connect():
    """Open a database connection for the configured DATABASE_URL."""
    kind, target = parse_database_url(get_settings().DATABASE_URL)
    if kind == "sqlite":
        path = Path(target)
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    try:
        import psycopg
        from psycopg.rows import dict_row
    except ImportError as exc:
        raise RuntimeError(
            "DATABASE_URL points at Postgres but the 'psycopg' package is not "
            "installed. Run: pip install 'psycopg[binary]'."
        ) from exc
    return _PgConn(psycopg.connect(target, row_factory=dict_row, autocommit=False))


def init_db(conn=None) -> None:
    own = conn is None
    conn = conn if conn is not None else connect()
    try:
        if isinstance(conn, _PgConn):
            for stmt in _split_statements(pg_schema()):
                conn.execute(stmt)
        else:
            conn.executescript(SCHEMA)
        conn.commit()
    finally:
        if own:
            conn.close()


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def row_to_dict(row) -> dict | None:
    return dict(row) if row is not None else None


def rows_to_dicts(rows) -> list[dict]:
    return [dict(r) for r in rows]


def jdumps(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def jloads(raw: str | None, default=None):
    if not raw:
        return default
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return default


def get_db() -> Iterator:
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()
