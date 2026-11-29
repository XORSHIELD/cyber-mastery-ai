"""Gamification: XP ranks, weekly challenge, monthly reports."""
import unittest

from app import repositories as repo
from app.services import adaptive, gamification, submission, weekly
from tests.harness import make_test_db


class RankTests(unittest.TestCase):
  def test_xp_level_boundaries(self):
    self.assertEqual(gamification.xp_level(0), (1, "Novice"))
    self.assertEqual(gamification.xp_level(99), (1, "Novice"))
    self.assertEqual(gamification.xp_level(100), (2, "Apprentice"))
    self.assertEqual(gamification.xp_level(600), (4, "Specialist"))
    self.assertEqual(gamification.xp_level(99999), (8, "Legend"))

  def test_weekly_bonus(self):
    self.assertGreater(gamification.xp_for_attempt(80, "weekly", 12),
                       gamification.xp_for_attempt(80, "practice", 12))


class WeeklyTests(unittest.TestCase):
  def setUp(self):
    self.conn = make_test_db()
    self.addCleanup(self.conn.close)
    self.user = repo.create_user(self.conn, "weekly@test.local", "x", "Weekly")
    self.uid = self.user["id"]

  def test_pack_deterministic_and_complete(self):
    a = weekly.build_weekly(self.conn, self.uid, "2026-01-05")
    b = weekly.build_weekly(self.conn, self.uid, "2026-01-05")
    self.assertEqual([q["id"] for q in a["questions"]],
                     [q["id"] for q in b["questions"]])
    self.assertEqual(len(a["questions"]), 12)
    self.assertEqual([s["key"] for s in a["sections"]],
                     ["core", "scenarios", "revision"])
    self.assertFalse(a["completed"])

  def test_completion_marks_week_done(self):
    topic = repo.get_topic_by_slug(self.conn, "tcp-udp")
    q = repo.query_questions(self.conn, topic_ids=[topic["id"]], limit=1)[0]
    rep = submission.submit(self.conn, self.user, "weekly", "w", topic["id"],
                            [{"question_id": q["id"], "response": "x"}],
                            60, {"week": "2026-W02"})
    self.assertEqual(rep["mode"], "weekly")
    pack = weekly.build_weekly(self.conn, self.uid, "2026-W02")
    self.assertTrue(pack["completed"])


class MonthlyTests(unittest.TestCase):
  def setUp(self):
    self.conn = make_test_db()
    self.addCleanup(self.conn.close)
    self.user = repo.create_user(self.conn, "monthly@test.local", "x", "Monthly")
    self.uid = self.user["id"]

  def _attempt_in(self, pct, created_at):
    a = repo.create_attempt(self.conn, self.uid, "practice")
    repo.finalize_attempt(self.conn, a["id"], 10, pct / 10, pct, "band", 60)
    self.conn.execute("UPDATE attempts SET created_at = ? WHERE id = ?",
                      (created_at, a["id"]))
    self.conn.commit()

  def test_month_filters_and_sums(self):
    self._attempt_in(80.0, "2026-03-10T10:00:00+00:00")
    self._attempt_in(60.0, "2026-03-11T10:00:00+00:00")
    self._attempt_in(100.0, "2026-04-01T10:00:00+00:00")
    rep = adaptive.monthly_report(self.conn, self.uid, "2026-03")
    self.assertEqual(rep["attempts"], 2)
    self.assertEqual(rep["questions"], 20)
    self.assertEqual(rep["avg_score"], 70.0)
    self.assertEqual(rep["active_days"], 2)
    self.assertGreater(rep["xp_earned"], 0)

  def test_bad_month_rejected(self):
    with self.assertRaises(ValueError):
      adaptive.monthly_report(self.conn, self.uid, "march")
    with self.assertRaises(ValueError):
      adaptive.monthly_report(self.conn, self.uid, "2026-13")


if __name__ == "__main__":
  unittest.main()
