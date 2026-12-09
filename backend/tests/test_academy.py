"""Port & Protocol Mastery Academy: KB shape, curriculum refs, repo + API."""
import unittest

from app.seed.academy import ACADEMY_LEVELS, PROTOCOLS
from app.seed.topics import TOPICS
from tests.harness import AppTestCase, make_test_db

REQUIRED_FIELDS = {"port", "service", "full_name", "transport", "category",
                   "purpose", "how_it_works", "apps", "security", "vulns",
                   "nmap", "wireshark", "hardening", "scenario",
                   "memory_trick", "risk", "port_note"}


class AcademySeedTests(unittest.TestCase):
  def test_protocol_kb_shape(self):
    self.assertGreaterEqual(len(PROTOCOLS), 10)
    ports = [p["port"] for p in PROTOCOLS]
    self.assertEqual(len(set(ports)), len(ports), "duplicate ports")
    for p in PROTOCOLS:
      self.assertTrue(REQUIRED_FIELDS <= set(p), p.get("port"))
      self.assertGreaterEqual(p["port"], 1)
      self.assertLessEqual(p["port"], 65535)
      self.assertIn(p["transport"], {"TCP", "UDP", "TCP+UDP"}, p["port"])
      self.assertIn(p["risk"], {"low", "medium", "high", "critical"}, p["port"])
      for key in REQUIRED_FIELDS - {"apps"}:
        self.assertTrue(str(p[key]).strip(), f"{p['port']}.{key} empty")
      self.assertGreaterEqual(len(p["apps"]), 1, f"{p['port']}.apps empty")

  def test_curriculum_refs(self):
    slugs = {t[0] for t in TOPICS}
    self.assertEqual([lvl for lvl, *_ in ACADEMY_LEVELS], [1, 2, 3, 4, 5, 6])
    for lvl, title, desc, topics in ACADEMY_LEVELS:
      self.assertTrue(title and desc, lvl)
      self.assertGreaterEqual(len(topics), 2, lvl)
      for s in topics:
        self.assertIn(s, slugs, f"L{lvl}:{s}")


class AcademyRepoTests(unittest.TestCase):
  def test_upsert_list_get_roundtrip(self):
    from app import repositories as repo
    conn = make_test_db()
    self.addCleanup(conn.close)
    self.assertEqual(repo.count_protocols(conn), len(PROTOCOLS))
    ssh = repo.get_protocol_by_port(conn, 22)
    self.assertEqual(ssh["service"], "SSH")
    self.assertIsInstance(ssh["apps"], list)
    self.assertIsNone(repo.get_protocol_by_port(conn, 65000))
    self.assertTrue(all(r["risk"] == "critical"
                        for r in repo.list_protocols(conn, risk="critical")))
    self.assertEqual([p["service"] for p in repo.list_protocols(conn, q="mail")],
                     ["SMTP"])
    self.assertEqual(repo.list_protocols(conn, q="3389")[0]["service"], "RDP")
    # Idempotent re-seed adds nothing.
    import app.seed as seed_mod
    again = seed_mod.seed_conn(conn)
    self.assertEqual(again["protocols_added"], 0)


class AcademyApiTests(AppTestCase):
  def test_curriculum_lists_six_levels(self):
    r = self.client.get("/academy/curriculum")
    self.assertEqual(r.status_code, 200, r.text)
    body = r.json()
    self.assertEqual([lvl["level"] for lvl in body], [1, 2, 3, 4, 5, 6])
    self.assertTrue(all(lvl["topics"] for lvl in body))

  def test_protocols_list_detail_and_404(self):
    r = self.client.get("/academy/protocols")
    self.assertEqual(r.status_code, 200, r.text)
    self.assertGreaterEqual(len(r.json()), 10)
    r = self.client.get("/academy/protocols", params={"risk": "critical"})
    self.assertTrue(all(p["risk"] == "critical" for p in r.json()))
    r = self.client.get("/academy/protocols/443")
    self.assertEqual(r.status_code, 200, r.text)
    self.assertEqual(r.json()["service"], "HTTPS")
    r = self.client.get("/academy/protocols/65000")
    self.assertEqual(r.status_code, 404)

  def test_leaderboard_scopes_and_validation(self):
    for scope in ("global", "weekly", "monthly"):
      r = self.client.get("/academy/leaderboard", params={"scope": scope})
      self.assertEqual(r.status_code, 200, scope)
      self.assertEqual(r.json()["scope"], scope)
    r = self.client.get("/academy/leaderboard", params={"scope": "nope"})
    self.assertEqual(r.status_code, 400)

  def test_rank_and_position_need_auth(self):
    r = self.client.get("/academy/rank")
    self.assertEqual(r.status_code, 401)
    r = self.client.get("/academy/leaderboard/me")
    self.assertEqual(r.status_code, 401)
    h = self.auth()
    r = self.client.get("/academy/rank", headers=h)
    self.assertEqual(r.status_code, 200, r.text)
    self.assertEqual(r.json()["title"], "Network Rookie")
    r = self.client.get("/academy/leaderboard/me", headers=h)
    self.assertEqual(r.status_code, 200, r.text)
    self.assertIsNone(r.json()["rank"])

  def test_flashcards_and_schedule_need_auth(self):
    r = self.client.get("/academy/flashcards")
    self.assertEqual(r.status_code, 401)
    r = self.client.get("/academy/schedule")
    self.assertEqual(r.status_code, 401)
    r = self.client.post("/academy/flashcards/review",
                         json={"port": 22, "result": "know"})
    self.assertEqual(r.status_code, 401)

  def test_flashcards_review_flow(self):
    h = self.auth()
    r = self.client.get("/academy/flashcards", params={"count": 5},
                        headers=h)
    self.assertEqual(r.status_code, 200, r.text)
    deck = r.json()
    self.assertEqual(len(deck), 5)
    port = deck[0]["port"]
    r = self.client.post("/academy/flashcards/review", headers=h,
                         json={"port": port, "result": "know"})
    self.assertEqual(r.status_code, 200, r.text)
    self.assertEqual(r.json()["port"], port)
    self.assertEqual(r.json()["box"], 1)
    r = self.client.post("/academy/flashcards/review", headers=h,
                         json={"port": 65000, "result": "know"})
    self.assertEqual(r.status_code, 404)
    r = self.client.get("/academy/schedule", headers=h)
    self.assertEqual(r.status_code, 200, r.text)
    body = r.json()
    self.assertEqual(body["reviewed"], 1)
    self.assertGreaterEqual(body["total"], 10)
    self.assertEqual(body["boxes"]["1"], 1)


def _correct_response(q: dict) -> str:
  if q["qtype"] == "mcq":
    return q["options"][q["answer_key"]["index"]]
  return "True" if q["answer_key"]["value"] else "False"


class AcademyRankTests(unittest.TestCase):
  def test_thresholds_and_next(self):
    from app.services.academy_prog import academy_rank
    self.assertEqual(academy_rank(0)["title"], "Network Rookie")
    self.assertEqual(academy_rank(9.9)["rank"], 1)
    self.assertEqual(academy_rank(10)["title"], "Port Explorer")
    self.assertEqual(academy_rank(44.9)["title"], "Network Technician")
    self.assertEqual(academy_rank(45)["title"], "Protocol Specialist")
    self.assertEqual(academy_rank(94.9)["title"], "Protocol Expert")
    top = academy_rank(95)
    self.assertEqual((top["rank"], top["title"]), (10, "Network Master"))
    self.assertIsNone(top["next_title"])
    self.assertIsNone(top["next_at"])
    mid = academy_rank(30)
    self.assertEqual((mid["next_title"], mid["next_at"]),
                     ("Protocol Specialist", 45))

  def test_mastery_averages_all_slugs(self):
    from app import repositories as repo
    from app.services.academy_prog import academy_mastery, academy_slugs
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "rank@test.local", "x", "Ranky")
    self.assertEqual(academy_mastery(conn, user["id"]), 0.0)
    slugs = academy_slugs()
    first = repo.get_topic_by_slug(conn, slugs[0])
    repo.upsert_progress(conn, user["id"], first["id"], seen=5, mastery=100)
    self.assertEqual(academy_mastery(conn, user["id"]),
                     round(100 / len(slugs), 1))


class AcademyBadgeTests(unittest.TestCase):
  def test_rules_and_idempotent(self):
    from app import repositories as repo
    from app.services.academy_prog import academy_slugs, check_academy_badges
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "badge@test.local", "x", "Badgy")
    by_slug = {t["slug"]: t["id"] for t in repo.list_topics(conn)}
    for slug, seen, mastery in (
        ("network-ports-protocols", 25, 60), ("dns-dhcp-http", 15, 60),
        ("tcp-udp", 20, 60), ("wireshark-packets", 5, 60),
        ("firewalls-network-security", 3, 60)):
      repo.upsert_progress(conn, user["id"], by_slug[slug],
                           seen=seen, mastery=mastery)
    earned = check_academy_badges(conn, user)
    self.assertEqual(set(earned), {"port-scanner", "protocol-investigator",
                                  "http-explorer", "dns-detective",
                                  "tcp-specialist", "udp-specialist",
                                  "wireshark-analyst", "packet-hunter",
                                  "firewall-defender"})
    self.assertEqual(check_academy_badges(conn, user), [])
    for slug in academy_slugs():
      repo.upsert_progress(conn, user["id"], by_slug[slug],
                           seen=10, mastery=90)
    self.assertEqual(check_academy_badges(conn, user), ["networking-master"])


class AcademyLeaderboardTests(unittest.TestCase):
  def test_scopes_positions_and_backdate(self):
    from datetime import datetime, timedelta, timezone
    from app import repositories as repo
    from app.services import academy_prog
    from app.services.submission import submit
    conn = make_test_db()
    self.addCleanup(conn.close)
    a = repo.create_user(conn, "lead-a@test.local", "x", "Ada")
    b = repo.create_user(conn, "lead-b@test.local", "x", "")
    qs = repo.query_questions(conn, qtypes=["mcq", "tf"], limit=10)
    submit(conn, a, "practice", "", None,
           [{"question_id": q["id"], "response": _correct_response(q)}
            for q in qs[:5]], 60, {})
    submit(conn, b, "practice", "", None,
           [{"question_id": q["id"], "response": "zzz"} for q in qs[:5]], 60, {})
    board = academy_prog.leaderboard(conn, "global")
    self.assertEqual([e["display_name"] for e in board["entries"]],
                     ["Ada", "Anonymous"])
    self.assertGreater(board["entries"][0]["xp"], board["entries"][1]["xp"])
    pos = academy_prog.user_position(conn, a["id"], "global")
    self.assertEqual((pos["rank"], pos["total"]), (1, 2))
    self.assertEqual(academy_prog.leaderboard(conn, "weekly")["total"], 2)
    old = (datetime.now(timezone.utc) - timedelta(days=40)).isoformat(timespec="seconds")
    conn.execute("UPDATE attempts SET created_at = ? WHERE user_id = ?",
                 (old, b["id"]))
    conn.execute("UPDATE user_badges SET earned_at = ? WHERE user_id = ?",
                 (old, b["id"]))
    conn.commit()
    self.assertEqual(academy_prog.leaderboard(conn, "weekly")["total"], 1)
    self.assertEqual(academy_prog.leaderboard(conn, "monthly")["total"], 1)
    self.assertEqual(academy_prog.leaderboard(conn, "global")["total"], 2)
    stranger = academy_prog.user_position(conn, 999999, "global")
    self.assertIsNone(stranger["rank"])


class AcademyFlashcardTests(unittest.TestCase):
  def test_deck_review_boxes_and_xp_cap(self):
    from app import repositories as repo
    from app.services.academy_prog import flash_deck, flash_review
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "flash@test.local", "x", "Flashy")
    deck = flash_deck(conn, user["id"], count=5)
    self.assertEqual(len(deck), 5)
    self.assertTrue(all(c["box"] == 0 for c in deck))
    ports = [c["port"] for c in deck]
    r1 = flash_review(conn, user, ports[0], "know", today="2026-01-01")
    self.assertEqual((r1["box"], r1["next_review"], r1["xp_earned"]),
                     (1, "2026-01-02", 1))
    r2 = flash_review(conn, repo.get_user_by_id(conn, user["id"]),
                      ports[0], "know", today="2026-01-01")
    self.assertEqual(r2["xp_earned"], 0)  # farmed repeat pays nothing
    r3 = flash_review(conn, repo.get_user_by_id(conn, user["id"]),
                      ports[0], "know", today="2026-01-02")
    self.assertEqual((r3["box"], r3["next_review"], r3["xp_earned"]),
                     (3, "2026-01-09", 1))  # box 3 -> +7 days
    r4 = flash_review(conn, repo.get_user_by_id(conn, user["id"]),
                      ports[1], "dontknow", today="2026-01-02")
    self.assertEqual((r4["box"], r4["next_review"]), (1, "2026-01-03"))
    # Due ordering: due cards first (weakest boxes first), unseen fill after.
    deck2 = flash_deck(conn, user["id"], count=12, today="2026-02-01")
    boxes = [c["box"] for c in deck2]
    self.assertEqual(boxes[:2], [1, 3])
    self.assertTrue(all(b == 0 for b in boxes[2:]))
    self.assertEqual(len(deck2), 12)

  def test_box_caps_at_five(self):
    from app import repositories as repo
    from app.services.academy_prog import flash_review
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "flashcap@test.local", "x", "Cap")
    box = 0
    for day in range(1, 9):
      u = repo.get_user_by_id(conn, user["id"])
      out = flash_review(conn, u, 22, "know", today=f"2026-03-{day:02d}")
      box = out["box"]
    self.assertEqual(box, 5)
    self.assertEqual(out["next_review"], "2026-04-07")  # +30 days

  def test_schedule_counts_boxes_and_order(self):
    from app import repositories as repo
    from app.services.academy_prog import flash_review, flash_schedule
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "sched@test.local", "x", "Sched")
    empty = flash_schedule(conn, user["id"], today="2026-01-01")
    self.assertEqual((empty["due"], empty["reviewed"]), (0, 0))
    self.assertGreaterEqual(empty["total"], 10)
    self.assertEqual(empty["boxes"],
                     {"0": 0, "1": 0, "2": 0, "3": 0, "4": 0, "5": 0})
    flash_review(conn, user, 22, "know", today="2026-01-01")
    u = repo.get_user_by_id(conn, user["id"])
    flash_review(conn, u, 53, "dontknow", today="2026-01-01")
    early = flash_schedule(conn, user["id"], today="2026-01-01")
    self.assertEqual((early["due"], early["reviewed"]), (0, 2))
    self.assertEqual(early["boxes"]["1"], 2)
    self.assertEqual([c["port"] for c in early["cards"]], [22, 53])
    self.assertTrue(all(c["next_review"] == "2026-01-02"
                        for c in early["cards"]))
    late = flash_schedule(conn, user["id"], today="2026-01-05")
    self.assertEqual(late["due"], 2)

  def test_routes_return_valid_schema(self):
    from app import repositories as repo
    from app.routers import academy as academy_router
    from app.schemas import FlashcardOut, FlashScheduleOut
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "routesched@test.local", "x", "RS")
    body = FlashScheduleOut.model_validate(
      academy_router.revision_schedule(user=user, conn=conn)).model_dump()
    self.assertEqual((body["due"], body["reviewed"]), (0, 0))
    self.assertGreaterEqual(body["total"], 10)
    deck = academy_router.flashcards(count=3, user=user, conn=conn)
    self.assertEqual(len(deck), 3)
    for c in deck:
      FlashcardOut.model_validate(c)


class AcademyLabTests(unittest.TestCase):
  def test_ten_labs_valid_shape(self):
    from app.seed.labs import LABS
    self.assertEqual(len(LABS), 10)
    slugs = [lab["slug"] for lab in LABS]
    self.assertEqual(len(set(slugs)), 10)
    for lab in LABS:
      self.assertEqual(lab["category"], "Academy Lab", lab["slug"])
      self.assertTrue(lab["title"] and lab["briefing"], lab["slug"])
      self.assertGreaterEqual(len(lab["steps"]), 3, lab["slug"])
      for step in lab["steps"]:
        self.assertTrue(step["prompt"] and step["debrief"], lab["slug"])
        self.assertGreater(step.get("points", 0), 0, lab["slug"])
        if step.get("type") == "text":
          self.assertTrue(step.get("accept"), f"{lab['slug']} text accept")
        else:
          self.assertGreaterEqual(len(step.get("options", [])), 2, lab["slug"])
          self.assertIn(step["correct_index"],
                        range(len(step["options"])), lab["slug"])

  def test_labs_seeded_and_scored(self):
    from app import repositories as repo
    conn = make_test_db()
    self.addCleanup(conn.close)
    lab = repo.get_scenario(conn, "lab-01-nmap-discovery")
    self.assertIsNotNone(lab)
    self.assertEqual(lab["category"], "Academy Lab")
    self.assertGreater(lab["max_points"], 0)
    self.assertEqual(sum(1 for s in repo.list_scenarios(conn)
                         if s["category"] == "Academy Lab"), 10)


class AcademyCertificateTests(unittest.TestCase):
  def test_issue_verify_idempotent(self):
    from app import repositories as repo
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "cert@test.local", "x", "Certy")
    attempt = repo.create_attempt(conn, user["id"], "exam", "L2 exam")
    first = repo.issue_certificate(conn, user["id"], 2, 92.5, attempt["id"])
    self.assertTrue(first["verify_id"].startswith("XS-"))
    self.assertEqual(len(first["verify_id"]), 11)
    again = repo.issue_certificate(conn, user["id"], 2, 100.0, attempt["id"])
    self.assertEqual(again["verify_id"], first["verify_id"])
    self.assertEqual(again["score_pct"], 92.5)  # first pass stands
    found = repo.get_certificate_by_verify(conn, first["verify_id"].lower())
    self.assertEqual(found["user_id"], user["id"])
    self.assertEqual(found["display_name"], "Certy")
    self.assertIsNone(repo.get_certificate_by_verify(conn, "XS-NOPE1234"))
    self.assertEqual(len(repo.list_certificates(conn, user["id"])), 1)

  def test_submit_issues_on_level_exam_pass_only(self):
    from app import repositories as repo
    from app.services.submission import submit
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "exampass@test.local", "x", "Examy")
    qs = repo.query_questions(conn, qtypes=["mcq", "tf"], limit=10)
    good = [{"question_id": q["id"], "response": _correct_response(q)}
            for q in qs[:4]]
    report = submit(conn, user, "exam", "L2 exam", None, good, 120,
                    {"academy_level": 2})
    self.assertEqual(report["score_pct"], 100.0)
    self.assertTrue(report["certificate"].startswith("XS-"))
    bad = [{"question_id": q["id"], "response": "zzz"} for q in qs[:4]]
    failed = submit(conn, repo.get_user_by_id(conn, user["id"]),
                    "exam", "L3 exam", None, bad, 120, {"academy_level": 3})
    self.assertIsNone(failed["certificate"])
    practice = submit(conn, repo.get_user_by_id(conn, user["id"]),
                      "practice", "drill", None, good, 60, {"academy_level": 4})
    self.assertIsNone(practice["certificate"])
    plain = submit(conn, repo.get_user_by_id(conn, user["id"]),
                   "exam", "generic", None, good, 60, {})
    self.assertIsNone(plain["certificate"])
    self.assertEqual([c["level"] for c in
                      repo.list_certificates(conn, user["id"])], [2])

  def test_exam_status_and_report(self):
    from app import repositories as repo
    from app.services import academy_prog
    from app.services.submission import submit
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "examstat@test.local", "x", "Statty")
    fresh = academy_prog.exam_status(conn, user["id"])
    self.assertEqual([s["level"] for s in fresh], [1, 2, 3, 4, 5, 6])
    self.assertTrue(all(s["attempts"] == 0 and not s["passed"] for s in fresh))
    qs = repo.query_questions(conn, qtypes=["mcq", "tf"], limit=10)
    good = [{"question_id": q["id"], "response": _correct_response(q)}
            for q in qs[:4]]
    rep = submit(conn, user, "exam", "L1 exam", None, good, 90,
                 {"academy_level": 1})
    after = academy_prog.exam_status(conn, user["id"])
    l1 = [s for s in after if s["level"] == 1][0]
    self.assertEqual((l1["attempts"], l1["best_score"], l1["passed"]),
                     (1, 100.0, True))
    self.assertEqual(l1["certificate"], rep["certificate"])
    report = academy_prog.academy_report(conn, user["id"])
    self.assertEqual(report["exams_passed"], 1)
    self.assertEqual(len(report["levels"]), 6)
    self.assertEqual(report["levels"][0]["passed"], True)
    self.assertEqual(len(report["certificates"]), 1)
    self.assertIn("rank_title", report)
    self.assertIn("flash_due", report)

  def test_exam_routes_return_valid_schema(self):
    from app import repositories as repo
    from app.routers import academy as academy_router
    from app.schemas import (AcademyExamGenIn, AcademyExamStatus,
                             AcademyReportOut, CertificateOut, QuestionOut)
    conn = make_test_db()
    self.addCleanup(conn.close)
    user = repo.create_user(conn, "examroute@test.local", "x", "Routy")
    labs = academy_router.labs(conn=conn)
    self.assertEqual(len(labs), 10)
    self.assertTrue(all(l["category"] == "Academy Lab" for l in labs))
    for st in academy_router.exams(user=user, conn=conn):
      AcademyExamStatus.model_validate(st)
    gen = academy_router.generate_exam(
      body=AcademyExamGenIn(level=2, count=5), user=user, conn=conn)
    self.assertEqual(len(gen), 5)
    for q in gen:
      QuestionOut.model_validate(q)
    rep = AcademyReportOut.model_validate(
      academy_router.report(user=user, conn=conn)).model_dump()
    self.assertEqual(len(rep["levels"]), 6)
    self.assertEqual(academy_router.my_certificates(user=user, conn=conn), [])
    with self.assertRaises(Exception):
      academy_router.verify_certificate(code="XS-NOPE1234", conn=conn)
    attempt = repo.create_attempt(conn, user["id"], "exam", "L1 exam")
    cert = repo.issue_certificate(conn, user["id"], 1, 88.0, attempt["id"])
    shown = CertificateOut.model_validate(
      academy_router.verify_certificate(code=cert["verify_id"], conn=conn))
    self.assertEqual(shown.display_name, "Routy")


class AcademyPhase4ApiTests(AppTestCase):
  def test_labs_public(self):
    r = self.client.get("/academy/labs")
    self.assertEqual(r.status_code, 200, r.text)
    labs = r.json()
    self.assertEqual(len(labs), 10)
    self.assertTrue(all(l["category"] == "Academy Lab" for l in labs))

  def test_exams_need_auth(self):
    self.assertEqual(self.client.get("/academy/exams").status_code, 401)
    self.assertEqual(self.client.post(
      "/academy/exams/generate", json={"level": 1}).status_code, 401)
    self.assertEqual(self.client.get("/academy/certificates").status_code, 401)
    self.assertEqual(self.client.get("/academy/report").status_code, 401)

  def test_exam_flow_and_certificate(self):
    h = self.auth()
    r = self.client.post("/academy/exams/generate", headers=h,
                         json={"level": 2, "count": 5})
    self.assertEqual(r.status_code, 200, r.text)
    self.assertEqual(len(r.json()), 5)
    r = self.client.get("/academy/exams", headers=h)
    self.assertEqual(r.status_code, 200, r.text)
    self.assertEqual(len(r.json()), 6)
    r = self.client.get("/academy/certificates", headers=h)
    self.assertEqual((r.status_code, r.json()), (200, []))
    r = self.client.get("/academy/report", headers=h)
    self.assertEqual(r.status_code, 200, r.text)
    self.assertEqual(len(r.json()["levels"]), 6)

  def test_verify_unknown_certificate(self):
    r = self.client.get("/academy/certificates/verify/XS-NOPE1234")
    self.assertEqual(r.status_code, 404)

  def test_match_order_generate_and_submit(self):
    from app import repositories as repo
    h = self.auth()
    r = self.client.post("/quiz/generate", headers=h,
                         json={"topic_slug": "network-ports-protocols",
                               "qtypes": ["match"], "count": 1,
                               "include_revision": False})
    self.assertEqual(r.status_code, 200, r.text)
    mq = r.json()[0]
    self.assertIn("left", mq["options"])
    key = repo.get_question(self.conn, mq["id"])["answer_key"]
    resp = ",".join(f"{k}:{v}" for k, v in
                    sorted(key["pairs"].items(), key=lambda kv: int(kv[0])))
    rep = self.client.post(
      "/attempts/submit", headers=h,
      json={"mode": "practice",
            "answers": [{"question_id": mq["id"], "response": resp}]}).json()
    self.assertEqual(rep["score_pct"], 100.0)
    r = self.client.post("/quiz/generate", headers=h,
                         json={"topic_slug": "tcp-udp", "qtypes": ["order"],
                               "count": 1, "include_revision": False})
    self.assertEqual(r.status_code, 200, r.text)
    oq = r.json()[0]
    order = repo.get_question(self.conn, oq["id"])["answer_key"]["order"]
    rep = self.client.post(
      "/attempts/submit", headers=h,
      json={"mode": "practice", "answers": [
        {"question_id": oq["id"], "response": ",".join(map(str, order))}]}).json()
    self.assertEqual(rep["score_pct"], 100.0)


if __name__ == "__main__":
  unittest.main()
