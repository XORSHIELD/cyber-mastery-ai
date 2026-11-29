"""Adaptive engine: difficulty bands, weak-topic priority, count safety."""
import unittest

from app import repositories as repo
from app.services import adaptive, question_engine
from tests.harness import make_test_db


class AdaptiveTests(unittest.TestCase):
  def setUp(self):
    self.conn = make_test_db()
    self.addCleanup(self.conn.close)
    self.user = repo.create_user(self.conn, "adapt@test.local", "x", "Adapt")
    self.uid = self.user["id"]

  def _progress(self, slug, seen, mastery):
    topic = repo.get_topic_by_slug(self.conn, slug)
    repo.upsert_progress(self.conn, self.uid, topic["id"], seen=seen,
                         accuracy=mastery / 100, mastery=mastery)

  def test_band_unknown_for_newcomers(self):
    self.assertIsNone(question_engine.adaptive_band(self.conn, self.uid, None))

  def test_bands_follow_mastery(self):
    topic = repo.get_topic_by_slug(self.conn, "tcp-udp")
    for mastery, want in ((10, [1, 2]), (50, [1, 2, 3]),
                          (80, [2, 3, 4]), (95, [3, 4, 5])):
      repo.upsert_progress(self.conn, self.uid, topic["id"], seen=10,
                           accuracy=mastery / 100, mastery=mastery)
      self.assertEqual(question_engine.adaptive_band(self.conn, self.uid, [topic["id"]]),
                       want, mastery)

  def test_band_scoped_to_topics(self):
    self._progress("tcp-udp", seen=10, mastery=95)
    other = repo.get_topic_by_slug(self.conn, "sqli")
    self.assertIsNone(question_engine.adaptive_band(self.conn, self.uid, [other["id"]]))

  def test_weak_topics_sort_first(self):
    topic = repo.get_topic_by_slug(self.conn, "tcp-udp")
    qs = repo.query_questions(self.conn, topic_ids=[topic["id"]], limit=10)
    for q in qs[:3]:
      adaptive.record_result(self.conn, self.uid, q, 0.0)
    self.assertIn(topic["id"], question_engine.priority_topic_ids(self.conn, self.uid))
    picked = question_engine.generate(self.conn, self.uid, count=5, seed=42,
                                      include_revision=False)
    self.assertEqual(len(picked), 5)
    self.assertEqual(picked[0]["topic_id"], topic["id"])

  def test_narrow_band_widens_to_fill_count(self):
    topic = repo.get_topic_by_slug(self.conn, "tcp-udp")
    self._progress("tcp-udp", seen=10, mastery=95)  # band [3,4,5]: only 1 d3 here
    picked = question_engine.generate(self.conn, self.uid, topic_ids=[topic["id"]],
                                      count=6, seed=7, include_revision=False)
    self.assertEqual(len(picked), 6)


class TotalsTests(unittest.TestCase):
  def setUp(self):
    self.conn = make_test_db()
    self.addCleanup(self.conn.close)
    self.uid = repo.create_user(self.conn, "totals@test.local", "x", "Totals")["id"]

  def _attempt(self, pct):
    a = repo.create_attempt(self.conn, self.uid, "practice")
    repo.finalize_attempt(self.conn, a["id"], 10, pct / 10, pct, "band", 60)

  def test_trend_needs_two_attempts(self):
    self.assertIsNone(repo.user_totals(self.conn, self.uid)["trend_pp"])
    self._attempt(50.0)
    self.assertIsNone(repo.user_totals(self.conn, self.uid)["trend_pp"])

  def test_trend_compares_recent_vs_older(self):
    for pct in (50.0, 50.0, 100.0, 100.0):
      self._attempt(pct)
    totals = repo.user_totals(self.conn, self.uid)
    self.assertEqual(totals["trend_pp"], 50.0)
    self.assertEqual(totals["questions"], 40)


if __name__ == "__main__":
  unittest.main()
