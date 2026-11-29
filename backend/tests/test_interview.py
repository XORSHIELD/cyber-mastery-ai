"""Interview follow-ups: gap targeting, coverage merging, edge cases."""
import unittest

from app import repositories as repo
from app.services import interview as interview_svc
from tests.harness import make_test_db


class FollowupTests(unittest.TestCase):
  def setUp(self):
    self.conn = make_test_db()
    self.addCleanup(self.conn.close)
    topic = repo.get_topic_by_slug(self.conn, "soc-intro")
    self.qid = repo.add_question(
      self.conn, topic["id"], "interview", 3, "How do you triage a suspicious logon?",
      None, {"summary": "Verify, scope, contain."},
      [{"label": "verify identity", "weight": 1, "concepts": ["alpha-seven"]},
       {"label": "scope blast radius", "weight": 1, "concepts": ["beta-nine"]}],
      "", "soc-analyst", "test", 1)

  def test_targets_uncovered_item(self):
    out = interview_svc.followup(self.conn, self.qid, "First I check alpha-seven signals.")
    assert out is not None
    self.assertEqual(out["newly_covered"], ["verify identity"])
    self.assertEqual(out["still_missing"], ["scope blast radius"])
    self.assertIn("scope blast radius", out["followup_prompt"])

  def test_merges_coverage_across_turns(self):
    out = interview_svc.followup(self.conn, self.qid, "Then beta-nine checks.",
                                 ["verify identity"])
    assert out is not None
    self.assertEqual(out["newly_covered"], ["scope blast radius"])
    self.assertEqual(out["still_missing"], [])
    self.assertIsNone(out["followup_prompt"])

  def test_unknown_or_rubricless_question(self):
    self.assertIsNone(interview_svc.followup(self.conn, 99999999, "x"))
    topic = repo.get_topic_by_slug(self.conn, "soc-intro")
    mcq = repo.add_question(self.conn, topic["id"], "mcq", 1, "Pick one.",
                            ["A", "B"], {"index": 0}, None, "", "", "test", 1)
    self.assertIsNone(interview_svc.followup(self.conn, mcq, "A"))


if __name__ == "__main__":
  unittest.main()
