"""Email verification: gate, code round-trip, expiry, attempts, resend."""
import unittest
from unittest.mock import patch

from tests.harness import AppTestCase


class VerifyTests(AppTestCase):
  def setUp(self):
    super().setUp()
    self.codes = []
    codes = self.codes

    def fake_send(to_email, code):
      codes.append(code)
      return "console"

    self._patcher = patch("app.routers.auth.send_code", side_effect=fake_send)
    self._patcher.start()
    self.addCleanup(self._patcher.stop)
    type(self)._n = getattr(type(self), "_n", 0) + 1
    self.email = f"verify{type(self)._n}-{id(self)}@test.local"

  def _register(self):
    r = self.client.post("/auth/register",
                         json={"email": self.email, "password": "Password123!"})
    self.assertEqual(r.status_code, 201, r.text)
    return r.json()["access_token"]

  def test_unverified_blocked_until_code(self):
    tok = self._register()
    h = {"Authorization": f"Bearer {tok}"}
    r = self.client.get("/auth/me", headers=h)
    self.assertEqual(r.status_code, 401)
    self.assertIn("Verify", r.json()["detail"])
    self.assertEqual(len(self.codes), 1)
    r = self.client.post("/auth/verify",
                         json={"email": self.email, "code": self.codes[-1]})
    self.assertEqual(r.status_code, 200)
    h2 = {"Authorization": f"Bearer {r.json()['access_token']}"}
    self.assertEqual(self.client.get("/auth/me", headers=h2).status_code, 200)

  def test_wrong_code_then_locked(self):
    self._register()
    for _ in range(5):
      r = self.client.post("/auth/verify",
                           json={"email": self.email, "code": "000000"})
      self.assertEqual(r.status_code, 400)
    r = self.client.post("/auth/verify",
                         json={"email": self.email, "code": "000000"})
    self.assertEqual(r.status_code, 429)
    r = self.client.post("/auth/resend", json={"email": self.email})
    self.assertTrue(r.json()["sent"])
    r = self.client.post("/auth/verify",
                         json={"email": self.email, "code": self.codes[-1]})
    self.assertEqual(r.status_code, 200)

  def test_expired_code(self):
    self._register()
    self.conn.execute("UPDATE email_verifications SET expires_at = '2000-01-01T00:00:00+00:00'"
                      " WHERE user_id = (SELECT id FROM users WHERE email = ?)",
                      (self.email,))
    self.conn.commit()
    r = self.client.post("/auth/verify",
                         json={"email": self.email, "code": self.codes[-1]})
    self.assertEqual(r.status_code, 410)

  def test_unknown_email(self):
    r = self.client.post("/auth/verify",
                         json={"email": "nobody@test.local", "code": "123456"})
    self.assertEqual(r.status_code, 404)
    r = self.client.post("/auth/resend", json={"email": "nobody@test.local"})
    self.assertEqual(r.status_code, 404)


if __name__ == "__main__":
  unittest.main()
