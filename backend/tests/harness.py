"""Shared test harness: real app + real seeded DB in a temp file."""
from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.database import get_db, init_db
from app.main import app
from app.seed import seed_conn


def make_test_db() -> sqlite3.Connection:
  tmp = Path(tempfile.mkdtemp(prefix="xorshield-test-"))
  # TestClient serves requests from its own portal thread; requests run
  # sequentially, so sharing this connection across threads is safe.
  conn = sqlite3.connect(str(tmp / "test.db"), check_same_thread=False)
  conn.row_factory = sqlite3.Row
  conn.execute("PRAGMA foreign_keys = ON")
  init_db(conn)
  seed_conn(conn)  # the real production loader, into this temp DB
  return conn


class AppTestCase(unittest.TestCase):
  @classmethod
  def setUpClass(cls):
    cls.conn = make_test_db()
    # NOTE: get_db is bound at module import on purpose. Some suites reload
    # app.database mid-run; rebinding here would key the override to a new
    # function object the routers don't use, silently routing requests at
    # the real dev database instead of this temp one.

    def _override():
      yield cls.conn

    app.dependency_overrides[get_db] = _override
    cls.client = TestClient(app, base_url="http://test")
    cls._n = 0

  @classmethod
  def tearDownClass(cls):
    app.dependency_overrides.clear()
    cls.client.close()
    cls.conn.close()

  def setUp(self):
    # The rate limiter is intentionally shared (real DB, all workers), so
    # reset its budget before every HTTP test for determinism.
    from app.database import RATE_HITS_DDL, connect
    conn = connect()
    try:
      conn.execute(RATE_HITS_DDL)
      conn.execute("DELETE FROM rate_hits")
      conn.commit()
    finally:
      conn.close()

  def auth(self, **kw) -> dict:
    from app import repositories as _repo
    type(self)._n += 1
    email = kw.pop("email", f"user{type(self)._n}-{id(self)}@test.local")
    body = {"email": email, "password": "Password123!", "display_name": "Tester"}
    body.update(kw)
    r = self.client.post("/auth/register", json=body)
    self.assertEqual(r.status_code, 201, r.text)
    # Simulate the email round-trip the real flow requires (covered by
    # test_auth_verification); other tests run as verified users.
    user = _repo.get_user_by_email(self.conn, email)
    _repo.clear_verification(self.conn, user["id"])
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
