"""Adversarial checks: forged tokens, IDOR, injection strings, oversized input."""
import unittest

from tests.harness import AppTestCase


class HardeningTests(AppTestCase):
  def test_forged_and_broken_tokens_rejected(self):
    for bad in ("garbage", "a.b.c", "Bearer", ""):
      r = self.client.get("/auth/me", headers={"Authorization": f"Bearer {bad}"})
      self.assertEqual(r.status_code, 401, bad)
    h = self.auth()
    tok = h["Authorization"].split(" ", 1)[1]
    head, pay, sig = tok.split(".")
    flipped = ("A" if pay[0] != "A" else "B") + pay[1:]
    r = self.client.get("/auth/me", headers={"Authorization": f"Bearer {head}.{flipped}.{sig}"})
    self.assertEqual(r.status_code, 401)

  def test_cross_user_attempt_isolated(self):
    h = self.auth()
    qs = self.client.post("/quiz/generate", headers=h,
                          json={"count": 3, "qtypes": ["mcq"],
                                "include_revision": False}).json()
    rep = self.client.post(
      "/attempts/submit", headers=h,
      json={"mode": "practice",
            "answers": [{"question_id": q["id"], "response": "zzz"} for q in qs]}).json()
    other = self.auth()
    r = self.client.get(f"/attempts/{rep['attempt_id']}", headers=other)
    self.assertEqual(r.status_code, 404)
    mine = self.client.get("/attempts", headers=other).json()
    self.assertTrue(all(a["id"] != rep["attempt_id"] for a in mine))

  def test_injection_strings_are_inert(self):
    evil = "' OR '1'='1"
    r = self.client.post("/auth/login", json={"email": evil, "password": evil})
    self.assertIn(r.status_code, (401, 422))
    self.assertEqual(self.client.get("/topics/x' OR '1'='1").status_code, 404)
    h = self.auth()
    r = self.client.patch("/auth/me", headers=h, json={"display_name": evil})
    self.assertEqual(r.json()["display_name"], evil)

  def test_script_payload_round_trips_as_text(self):
    h = self.auth()
    payload = "<script>alert(1)</script>"
    r = self.client.patch("/auth/me", headers=h, json={"display_name": payload})
    self.assertEqual(r.json()["display_name"], payload)
    me = self.client.get("/auth/me", headers=h).json()
    self.assertEqual(me["display_name"], payload)

  def test_oversized_input_rejected(self):
    h = self.auth()
    r = self.client.post("/tutor/chat", headers=h, json={"message": "x" * 5000})
    self.assertEqual(r.status_code, 422)
    r = self.client.post("/attempts/submit", headers=h,
                         json={"mode": "practice", "title": "t" * 200, "answers": []})
    self.assertEqual(r.status_code, 422)

  def test_wrong_method_not_found(self):
    self.assertEqual(self.client.get("/auth/register").status_code, 405)
    self.assertEqual(self.client.get("/no-such-route").status_code, 404)


if __name__ == "__main__":
  unittest.main()
