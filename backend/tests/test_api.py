"""End-to-end API tests: real HTTP through the real seeded app."""
import unittest

from app import repositories as repo
from app.security import hash_password
from tests.harness import AppTestCase


def correct_response(q) -> str:
  t, k = q["qtype"], q["answer_key"]
  if t in ("mcq", "decision"):
    return q["options"][k["index"]]
  if t == "tf":
    return "True" if k["value"] else "False"
  if t == "fill":
    return k["answers"][0]
  if t == "command":
    return k["commands"][0]
  if t == "match":
    return ",".join(f"{a}:{b}" for a, b in
                    sorted(k["pairs"].items(), key=lambda kv: int(kv[0])))
  if t == "order":
    return ",".join(str(x) for x in k["order"])
  return " ".join(item["concepts"][0] for item in (q["rubric"] or []))


WRONG = "zzz-nope-no-such-answer"


class ApiTests(AppTestCase):
  # ---- auth ----
  def test_register_login_me(self):
    h = self.auth()
    r = self.client.get("/auth/me", headers=h)
    self.assertEqual(r.status_code, 200)
    self.assertEqual(r.json()["role"], "learner")
    r = self.client.patch("/auth/me", headers=h, json={"level": "advanced"})
    self.assertEqual(r.json()["level"], "advanced")

  def test_password_change(self):
    email = f"pwchange-{id(self)}@test.local"
    self.client.post("/auth/register",
                     json={"email": email, "password": "Password123!"})
    uid = repo.get_user_by_email(self.conn, email)["id"]
    repo.clear_verification(self.conn, uid)
    login = self.client.post("/auth/login",
                             json={"email": email, "password": "Password123!"}).json()
    h = {"Authorization": f"Bearer {login['access_token']}"}
    r = self.client.post("/auth/password", headers=h,
                         json={"current_password": "wrong-one",
                               "new_password": "NewPassword123!"})
    self.assertEqual(r.status_code, 401)
    r = self.client.post("/auth/password", headers=h,
                         json={"current_password": "Password123!",
                               "new_password": "short"})
    self.assertEqual(r.status_code, 422)
    r = self.client.post("/auth/password", headers=h,
                         json={"current_password": "Password123!",
                               "new_password": "NewPassword123!"})
    self.assertEqual(r.status_code, 200)
    r = self.client.post("/auth/login",
                         json={"email": email, "password": "NewPassword123!"})
    self.assertEqual(r.status_code, 200)
    r = self.client.post("/auth/login",
                         json={"email": email, "password": "Password123!"})
    self.assertEqual(r.status_code, 401)

  def test_account_deletion_erases_user_data(self):
    email = f"bye-{id(self)}@test.local"
    self.client.post("/auth/register",
                     json={"email": email, "password": "Password123!"})
    uid = repo.get_user_by_email(self.conn, email)["id"]
    repo.clear_verification(self.conn, uid)
    login = self.client.post("/auth/login",
                             json={"email": email, "password": "Password123!"}).json()
    h = {"Authorization": f"Bearer {login['access_token']}"}
    me = self.client.get("/auth/me", headers=h).json()
    r = self.client.delete("/auth/me", headers=h)
    self.assertEqual(r.json(), {"deleted": True})
    self.assertEqual(self.client.get("/auth/me", headers=h).status_code, 401)
    self.assertIsNone(repo.get_user_by_id(self.conn, me["id"]))
    self.assertEqual(repo.list_attempts(self.conn, me["id"]), [])
    rows = self.conn.execute("SELECT detail FROM audit WHERE action = 'register'").fetchall()
    self.assertFalse(any(email in (r["detail"] or "") for r in rows))

  def test_profile_career_and_level(self):
    h = self.auth()
    r = self.client.patch("/auth/me", headers=h,
                          json={"career_path": "SOC Analyst", "level": "intermediate",
                                "display_name": "Casey"})
    body = r.json()
    self.assertEqual(body["career_path"], "SOC Analyst")
    self.assertEqual(body["level"], "intermediate")
    self.assertEqual(body["display_name"], "Casey")
    r = self.client.patch("/auth/me", headers=h, json={"level": "expert"})
    self.assertEqual(r.status_code, 422)

  def test_register_conflicts_and_validation(self):
    h = self.auth(email="dup@test.local")
    r = self.client.post("/auth/register",
                         json={"email": "dup@test.local", "password": "Password123!"})
    self.assertEqual(r.status_code, 409)
    r = self.client.post("/auth/register", json={"email": "bad", "password": "Password123!"})
    self.assertEqual(r.status_code, 422)
    r = self.client.post("/auth/register", json={"email": "x@y.zz", "password": "short"})
    self.assertEqual(r.status_code, 422)
    r = self.client.post("/auth/login", json={"email": "dup@test.local", "password": "nope-nope"})
    self.assertEqual(r.status_code, 401)

  def test_auth_required(self):
    self.assertEqual(self.client.get("/progress/overview").status_code, 401)
    self.assertEqual(self.client.get("/auth/me", headers={"Authorization": "Bearer junk"}).status_code, 401)

  def test_rate_limit_429(self):
    for _ in range(60):
      r = self.client.get("/auth/me", headers={"Authorization": "Bearer x"})
      self.assertEqual(r.status_code, 401)
    r = self.client.get("/auth/me", headers={"Authorization": "Bearer x"})
    self.assertEqual(r.status_code, 429)

  # ---- curriculum ----
  def test_topics(self):
    r = self.client.get("/topics")
    self.assertEqual(len(r.json()), 65)
    r = self.client.get("/topics/tcp-udp")
    body = r.json()
    self.assertGreaterEqual(len(body["lessons"]), 1)
    self.assertIn("handshake", body["lessons"][0]["body_md"])
    self.assertEqual(self.client.get("/topics/nope").status_code, 404)

  # ---- quiz ----
  def test_generate_filters_and_no_leak(self):
    h = self.auth()
    r = self.client.post("/quiz/generate", headers=h,
                         json={"topic_slug": "tcp-udp", "count": 5})
    qs = r.json()
    self.assertEqual(len(qs), 5)
    self.assertTrue(all(q["topic_slug"] == "tcp-udp" for q in qs))
    self.assertNotIn("answer_key", str(qs))
    r = self.client.post("/quiz/generate", headers=h,
                         json={"count": 10, "qtypes": ["mcq"], "include_revision": False})
    self.assertEqual(len(r.json()), 10)
    self.assertTrue(all(q["qtype"] == "mcq" for q in r.json()))
    r = self.client.post("/quiz/generate", headers=h, json={"topic_slug": "nope"})
    self.assertEqual(r.status_code, 404)

  def _submit_mcq(self, n_correct: int, total: int = 10):
    h = self.auth()
    qs = self.client.post("/quiz/generate", headers=h,
                          json={"count": total, "qtypes": ["mcq"],
                                "include_revision": False}).json()
    answers = []
    for i, q in enumerate(qs):
      full = repo.get_question(self.conn, q["id"])
      answers.append({"question_id": q["id"],
                      "response": correct_response(full) if i < n_correct else WRONG})
    r = self.client.post("/attempts/submit", headers=h,
                         json={"mode": "exam", "answers": answers, "duration_seconds": 600})
    self.assertEqual(r.status_code, 200)
    return r.json(), h

  def test_band_boundaries(self):
    rep, _ = self._submit_mcq(9)
    self.assertEqual(rep["score_pct"], 90.0)
    self.assertEqual(rep["band"], "Outstanding — Mastered")
    rep, _ = self._submit_mcq(8)
    self.assertEqual(rep["band"], "Very Good — Strong Knowledge")
    rep, _ = self._submit_mcq(5)
    self.assertEqual(rep["band"], "Average — Needs Revision")
    rep, _ = self._submit_mcq(4)
    self.assertEqual(rep["band"], "Weak — Relearning Required")

  def test_report_shape_and_gamification(self):
    rep, h = self._submit_mcq(10)
    self.assertEqual(rep["num_questions"], 10)
    self.assertGreater(rep["xp_earned"], 0)
    self.assertIn("first-steps", rep["badges_earned"])
    self.assertTrue(rep["recommendations"])
    a0 = rep["answers"][0]
    for key in ("feedback", "explanation", "correct_answer", "points", "correct"):
      self.assertIn(key, a0)
    ov = self.client.get("/progress/overview", headers=h).json()
    self.assertGreaterEqual(ov["totals"]["questions"], 10)
    self.assertIn("first-steps", [b["slug"] for b in ov["badges"]])

  def test_mastery_needs_consistency(self):
    h = self.auth()
    qs = self.client.post("/quiz/generate", headers=h,
                          json={"topic_slug": "network-ports-protocols",
                                "count": 10, "include_revision": False}).json()
    self.assertEqual(len(qs), 10)
    answers = [{"question_id": q["id"],
                "response": correct_response(repo.get_question(self.conn, q["id"]))}
               for q in qs]
    rep = self.client.post("/attempts/submit", headers=h,
                           json={"mode": "exam", "topic_slug": "network-ports-protocols",
                                 "answers": answers}).json()
    self.assertEqual(rep["score_pct"], 100.0)
    ov = self.client.get("/progress/overview", headers=h).json()
    entry = next(t for t in ov["topics"] if t["slug"] == "network-ports-protocols")
    self.assertEqual(entry["seen"], 10)
    self.assertLess(entry["mastery"], 90)  # one perfect exam must not max mastery

  def test_attempt_history_and_detail(self):
    rep, h = self._submit_mcq(7)
    hist = self.client.get("/attempts", headers=h).json()
    self.assertGreaterEqual(len(hist), 1)
    det = self.client.get(f"/attempts/{rep['attempt_id']}", headers=h).json()
    self.assertEqual(len(det["answers"]), 10)
    self.assertIn("prompt", det["answers"][0])
    other = self.auth()
    self.assertEqual(self.client.get(f"/attempts/{rep['attempt_id']}", headers=other).status_code, 404)

  # ---- tutor ----
  def test_tutor_exam_guard(self):
    h = self.auth()
    r = self.client.post("/tutor/chat", headers=h,
                         json={"message": "What port is DNS?", "exam_active": True}).json()
    self.assertEqual(r["provider"], "guard")
    self.assertNotIn("53", r["reply_md"])

  def test_tutor_offline_teaching(self):
    h = self.auth()
    r = self.client.post("/tutor/chat", headers=h,
                         json={"message": "teach me TCP vs UDP"}).json()
    self.assertEqual(r["provider"], "offline")
    self.assertIn("TCP", r["reply_md"])
    self.assertIsNotNone(r["check_question"])
    self.assertEqual(r["check_question"]["topic_slug"], "tcp-udp")
    r = self.client.post("/tutor/chat", headers=h, json={"message": "xqzt blorp"}).json()
    self.assertIsNone(r["check_question"])

  def test_tutor_matches_singular_forms(self):
    h = self.auth()
    r = self.client.post("/tutor/chat", headers=h, json={"message": "firewall help"}).json()
    self.assertEqual(r["provider"], "offline")
    self.assertIsNotNone(r["check_question"])
    self.assertEqual(r["check_question"]["topic_slug"], "firewalls-network-security")

  def test_tutor_hedges_weak_match(self):
    h = self.auth()
    r = self.client.post("/tutor/chat", headers=h,
                         json={"message": "explain DNS simply"}).json()
    self.assertTrue(r["reply_md"].startswith("I read this as a question about"))
    self.assertEqual(r["check_question"]["topic_slug"], "dns-dhcp-http")

  # ---- interview ----
  def test_interview_flow(self):
    roles = self.client.get("/interview/roles").json()
    self.assertEqual(len(roles), 7)
    h = self.auth()
    pack = self.client.post("/interview/generate", headers=h,
                            json={"role": "soc-analyst", "count": 3}).json()
    self.assertEqual(len(pack["questions"]), 3)
    q = repo.get_question(self.conn, pack["questions"][0]["id"])
    rep = self.client.post("/attempts/submit", headers=h,
                           json={"mode": "interview", "meta": {"role": "soc-analyst"},
                                 "answers": [{"question_id": q["id"],
                                              "response": correct_response(q)}]}).json()
    self.assertEqual(rep["score_pct"], 100.0)
    self.assertIsNotNone(rep["answers"][0]["rubric_scores"])

  # ---- sims ----
  def test_sim_flow(self):
    sims = self.client.get("/sims").json()
    self.assertGreaterEqual(len(sims), 6)
    det = self.client.get("/sims/phish-triage").json()
    self.assertNotIn("correct_index", str(det["steps"]))
    self.assertNotIn("debrief", str(det["steps"][0]))
    h = self.auth()
    full = repo.get_scenario(self.conn, "phish-triage")
    answers = [{"index": i, "response": str(s["correct_index"])}
               for i, s in enumerate(full["steps"]) if s.get("type", "choice") == "choice"]
    rep = self.client.post("/sims/phish-triage/submit", headers=h,
                           json={"answers": answers}).json()
    self.assertEqual(rep["score_pct"], 100.0)
    self.assertIn("debrief", rep["steps"][0])

  def test_sim_text_step(self):
    h = self.auth()
    rep = self.client.post("/sims/linux-perm-audit/submit", headers=h, json={"answers": [
      {"index": 0, "response": "0"}, {"index": 1, "response": "1"},
      {"index": 2, "response": "find / -perm -4000"}]}).json()
    self.assertEqual(rep["score_pct"], 100.0)

  # ---- daily / tracks / voice / gamification ----
  def test_daily(self):
    h = self.auth()
    first = self.client.get("/daily", headers=h).json()
    second = self.client.get("/daily", headers=h).json()
    self.assertEqual([q["id"] for q in first["questions"]],
                     [q["id"] for q in second["questions"]])
    self.assertEqual(len(first["questions"]), 8)
    self.assertFalse(first["completed"])
    answers = [{"question_id": q["id"],
                "response": correct_response(repo.get_question(self.conn, q["id"]))}
               for q in first["questions"]]
    self.client.post("/attempts/submit", headers=h,
                     json={"mode": "daily", "meta": {"day": first["day"]}, "answers": answers})
    self.assertTrue(self.client.get("/daily", headers=h).json()["completed"])

  def test_tracks(self):
    tracks = self.client.get("/tracks").json()
    self.assertEqual(len(tracks), 8)
    h = self.auth()
    det = self.client.get("/tracks/network-plus", headers=h).json()
    self.assertGreater(len(det["topics"]), 5)
    mock = self.client.post("/quiz/generate", headers=h,
                            json={"track_slug": "network-plus", "count": 5}).json()
    self.assertEqual(len(mock), 5)

  def test_voice_transcripts(self):
    h = self.auth()
    r = self.client.post("/voice/transcripts", headers=h,
                         json={"kind": "answer", "text": "Port 443 is HTTPS."})
    self.assertEqual(r.status_code, 201)
    items = self.client.get("/voice/transcripts", headers=h).json()
    self.assertIn("Port 443", items[0]["text"])

  def test_gamification(self):
    _, h = self._submit_mcq(10)
    g = self.client.get("/gamification", headers=h).json()
    self.assertGreater(g["xp"], 0)
    self.assertEqual(g["level_number"], 1)
    self.assertTrue(any(b["earned"] for b in g["badges"]))

  # ---- admin ----
  def test_admin_rbac_and_crud(self):
    _, learner_h = self._submit_mcq(10)
    self.assertEqual(self.client.get("/admin/stats", headers=learner_h).status_code, 403)
    repo.create_user(self.conn, "admin@test.local", hash_password("Admin1234!"),
                     "Admin", "advanced", "", "admin")
    r = self.client.post("/auth/login",
                         json={"email": "admin@test.local", "password": "Admin1234!"})
    ah = {"Authorization": f"Bearer {r.json()['access_token']}"}
    stats = self.client.get("/admin/stats", headers=ah).json()
    for key in ("users", "attempts", "answers", "questions"):
      self.assertIn(key, stats)
    users = self.client.get("/admin/users", headers=ah).json()
    self.assertNotIn("password_hash", str(users))
    created = self.client.post("/admin/questions", headers=ah, json={
      "topic_slug": "tcp-udp", "qtype": "tf", "difficulty": 1,
      "prompt": "Admin test question?", "answer_key": {"value": True},
      "explanation": "test"}).json()
    qid = created["id"]
    patched = self.client.patch(f"/admin/questions/{qid}", headers=ah,
                                json={"difficulty": 2}).json()
    self.assertEqual(patched["difficulty"], 2)
    self.assertEqual(self.client.delete(f"/admin/questions/{qid}", headers=ah).json()["deleted"], qid)
    self.assertEqual(self.client.delete(f"/admin/questions/{qid}", headers=ah).status_code, 404)

  def _admin_headers(self):
    repo.create_user(self.conn, f"boss-{id(self)}-{self._testMethodName}@test.local",
                     hash_password("Admin1234!"), "Boss", "advanced", "", "admin")
    r = self.client.post("/auth/login",
                         json={"email": f"boss-{id(self)}-{self._testMethodName}@test.local",
                               "password": "Admin1234!"})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}

  def test_admin_users_roles(self):
    ah = self._admin_headers()
    learner = repo.create_user(self.conn, "staff@test.local", hash_password("x"),
                               "Staff", "beginner", "", "learner")
    r = self.client.patch(f"/admin/users/{learner['id']}", headers=ah,
                          json={"role": "admin"})
    self.assertEqual(r.json()["role"], "admin")
    me = self.client.get("/auth/me", headers=ah).json()
    r = self.client.patch(f"/admin/users/{me['id']}", headers=ah,
                          json={"role": "learner"})
    self.assertEqual(r.status_code, 400)
    r = self.client.patch("/admin/users/99999999", headers=ah, json={"role": "admin"})
    self.assertEqual(r.status_code, 404)
    h = self.auth()
    self.assertEqual(self.client.patch(f"/admin/users/{learner['id']}", headers=h,
                                       json={"role": "admin"}).status_code, 403)

  def test_admin_topics_lessons(self):
    ah = self._admin_headers()
    t = self.client.post("/admin/topics", headers=ah,
                         json={"slug": "adm-topic", "title": "Adm", "category": "Test"}).json()
    self.assertEqual(t["slug"], "adm-topic")
    self.assertEqual(self.client.post("/admin/topics", headers=ah,
                                      json={"slug": "adm-topic", "title": "X",
                                            "category": "Test"}).status_code, 409)
    les = self.client.post("/admin/lessons", headers=ah,
                           json={"topic_slug": "adm-topic", "title": "L1",
                                 "body_md": "Body", "key_points": ["p1"]}).json()
    self.assertEqual(les["title"], "L1")
    self.assertEqual(self.client.patch(f"/admin/lessons/{les['id']}", headers=ah,
                                       json={"title": "L1b"}).json()["title"], "L1b")
    self.assertEqual(self.client.delete("/admin/topics/adm-topic", headers=ah).status_code, 409)
    self.assertEqual(self.client.delete(f"/admin/lessons/{les['id']}",
                                        headers=ah).json()["deleted"], les["id"])
    self.assertEqual(self.client.delete("/admin/topics/adm-topic",
                                        headers=ah).json()["deleted"], "adm-topic")
    self.assertEqual(self.client.get("/topics/adm-topic").status_code, 404)

  def test_admin_tracks(self):
    ah = self._admin_headers()
    t = self.client.post("/admin/tracks", headers=ah,
                         json={"slug": "adm-track", "name": "Adm Track",
                               "topic_slugs": ["tcp-udp"]}).json()
    self.assertEqual(t["slug"], "adm-track")
    r = self.client.post("/admin/tracks", headers=ah,
                         json={"slug": "adm-track2", "name": "X",
                               "topic_slugs": ["nope"]})
    self.assertEqual(r.status_code, 400)
    r = self.client.patch("/admin/tracks/adm-track", headers=ah,
                          json={"name": "Adm Track 2"})
    self.assertEqual(r.json()["name"], "Adm Track 2")
    self.assertEqual(self.client.delete("/admin/tracks/adm-track",
                                        headers=ah).json()["deleted"], "adm-track")

  def test_admin_question_review_queue(self):
    ah = self._admin_headers()
    q = self.client.post("/admin/questions", headers=ah, json={
      "topic_slug": "tcp-udp", "qtype": "tf", "difficulty": 1,
      "prompt": "Unvalidated admin draft?", "answer_key": {"value": True},
      "validated": 0}).json()
    pending = self.client.get("/admin/questions?validated=0", headers=ah).json()
    self.assertTrue(any(x["id"] == q["id"] for x in pending))
    self.assertTrue(all(x["validated"] == 0 for x in pending))
    r = self.client.patch(f"/admin/questions/{q['id']}", headers=ah,
                          json={"validated": 1}).json()
    self.assertEqual(r["validated"], 1)
    pending = self.client.get("/admin/questions?validated=0", headers=ah).json()
    self.assertFalse(any(x["id"] == q["id"] for x in pending))
    self.client.delete(f"/admin/questions/{q['id']}", headers=ah)

  def test_admin_settings_kill_switch(self):
    from app.services import llm_provider as llm
    ah = self._admin_headers()
    s = self.client.get("/admin/settings", headers=ah).json()
    self.assertTrue(s["ai_enabled"])
    self.assertIn("openai_configured", s)
    self.assertNotIn("OPENAI_API_KEY", str(s))
    self.assertEqual(self.client.patch("/admin/settings", headers=ah,
                                       json={"ai_enabled": False}).json()["ai_enabled"], False)
    self.assertFalse(llm.ai_enabled(self.conn))
    self.client.patch("/admin/settings", headers=ah, json={"ai_enabled": True})
    self.assertTrue(llm.ai_enabled(self.conn))
    h = self.auth()
    self.assertEqual(self.client.get("/admin/settings", headers=h).status_code, 403)

  def test_admin_draft_validation(self):
    ah = self._admin_headers()
    r = self.client.post("/admin/questions/draft", headers=ah,
                         json={"topic_slug": "nope", "qtype": "mcq"})
    self.assertEqual(r.status_code, 404)
    r = self.client.post("/admin/questions/draft", headers=ah,
                         json={"topic_slug": "tcp-udp", "qtype": "interview"})
    self.assertEqual(r.status_code, 400)
    r = self.client.post("/admin/questions/draft", headers=ah,
                         json={"topic_slug": "tcp-udp", "qtype": "mcq"})
    self.assertEqual(r.status_code, 503)  # no API key in tests

  def test_admin_activity(self):
    ah = self._admin_headers()
    self.client.get("/topics")
    act = self.client.get("/admin/activity", headers=ah).json()
    self.assertIn("paths", act)
    self.assertTrue(any(p["path"] == "/topics" for p in act["paths"]))
    h = self.auth()
    self.assertEqual(self.client.get("/admin/activity", headers=h).status_code, 403)


if __name__ == "__main__":
  unittest.main()
