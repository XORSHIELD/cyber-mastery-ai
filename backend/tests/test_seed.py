"""Seed content validation: shapes, keys, references."""
import unittest

from app.routers.interview import ROLES
from app.services.grading import normalize
from app.seed.lessons_academy import LESSONS_ACADEMY
from app.seed.lessons_depth import LESSONS_DEPTH
from app.seed.lessons_rest import LESSONS_REST
from app.seed.questions_core import QUESTIONS_CORE
from app.seed.questions_depth import QUESTIONS_DEPTH
from app.seed.questions_formats import QUESTIONS_FORMATS
from app.seed.questions_interview import QUESTIONS_INTERVIEW
from app.seed.questions_net import QUESTIONS_NET
from app.seed.questions_ports_advanced import QUESTIONS_PORTS_ADVANCED
from app.seed.scenarios import SCENARIOS
from app.seed.topics import LESSONS, TOPICS
from app.seed.tracks import TRACKS

VALID_QTYPES = {"mcq", "tf", "fill", "short", "scenario", "troubleshooting",
                "command", "decision", "interview", "match", "order"}
ROLE_SLUGS = {s for s, _ in ROLES}


class SeedTests(unittest.TestCase):
  def test_topics_and_lessons(self):
    slugs = [t[0] for t in TOPICS]
    self.assertEqual(len(slugs), 65)
    self.assertEqual(len(set(slugs)), 65)
    covered = (set(LESSONS) | set(LESSONS_REST) | set(LESSONS_DEPTH)
               | set(LESSONS_ACADEMY))
    self.assertEqual(set(slugs), covered)
    merged: dict[str, list] = {}
    for slug, lessons in (list(LESSONS.items()) + list(LESSONS_REST.items())
                          + list(LESSONS_DEPTH.items())
                          + list(LESSONS_ACADEMY.items())):
      merged.setdefault(slug, []).extend(lessons)
      for title, body, points, level in lessons:
        self.assertTrue(title and body)
        self.assertGreaterEqual(len(points), 1, slug)
        self.assertIn(level, {"beginner", "intermediate", "advanced"})
    thin = sorted(s for s in slugs if len(merged.get(s, [])) < 2)
    self.assertEqual(thin, [], f"topics below 2 lessons: {thin}")

  def test_academy_lessons_have_tab_sections(self):
    bodies = [body for lessons in LESSONS_ACADEMY.values()
              for _, body, _, _ in lessons]
    self.assertGreaterEqual(len(bodies), 30)
    for body in bodies:
      i1 = body.find("## Simple explanation")
      i2 = body.find("## Technical explanation")
      i3 = body.find("## Expert explanation")
      self.assertTrue(0 <= i1 < i2 < i3, body[:60])

  def test_questions(self):
    slugs = {t[0] for t in TOPICS}
    all_q = (QUESTIONS_NET + QUESTIONS_CORE + QUESTIONS_INTERVIEW
             + QUESTIONS_DEPTH + QUESTIONS_PORTS_ADVANCED + QUESTIONS_FORMATS)
    self.assertGreater(len(all_q), 150)
    by_topic: dict[str, int] = {}
    for q in all_q:
      by_topic[q["topic"]] = by_topic.get(q["topic"], 0) + 1
    thin = sorted(s for s in slugs if by_topic.get(s, 0) < 10)
    self.assertEqual(thin, [], f"topics below 10 questions: {thin}")
    hard = [q for q in all_q if q["difficulty"] >= 4]
    self.assertGreaterEqual(len(hard), 10, "advanced band needs hard questions")
    self.assertTrue(any(q["difficulty"] == 5 for q in hard))
    for q in all_q:
      self.assertIn(q["topic"], slugs, q["prompt"][:40])
      self.assertIn(q["qtype"], VALID_QTYPES)
      self.assertGreaterEqual(q["difficulty"], 1)
      self.assertLessEqual(q["difficulty"], 5)
      self.assertTrue(q["prompt"])
      key = q["answer_key"]
      if q["qtype"] in {"mcq", "decision"}:
        self.assertGreaterEqual(len(q["options"]), 2)
        self.assertIn(key["index"], range(len(q["options"])))
        normed = [normalize(o) for o in q["options"] if normalize(o)]
        self.assertEqual(len(set(normed)), len(normed),
                         f"duplicate options: {q['prompt'][:50]}")
      elif q["qtype"] == "tf":
        self.assertIsInstance(key["value"], bool)
      elif q["qtype"] == "fill":
        self.assertTrue(key["answers"])
      elif q["qtype"] == "command":
        self.assertTrue(key["commands"])
      elif q["qtype"] == "match":
        left, right = q["options"]["left"], q["options"]["right"]
        self.assertGreaterEqual(len(left), 2, q["prompt"][:50])
        self.assertGreaterEqual(len(right), 2, q["prompt"][:50])
        pairs = {int(k): int(v) for k, v in key["pairs"].items()}
        self.assertEqual(set(pairs), set(range(len(left))), q["prompt"][:50])
        self.assertTrue(all(0 <= v < len(right) for v in pairs.values()),
                        q["prompt"][:50])
      elif q["qtype"] == "order":
        self.assertGreaterEqual(len(q["options"]), 3, q["prompt"][:50])
        order = [int(x) for x in key["order"]]
        self.assertEqual(sorted(order), list(range(len(q["options"]))),
                         q["prompt"][:50])
        self.assertNotEqual(order, sorted(order),
                            f"display already sorted: {q['prompt'][:50]}")
      else:
        self.assertTrue(q["rubric"], q["prompt"][:40])
        for item in q["rubric"]:
          self.assertTrue(item["concepts"], q["prompt"][:40])
      if q["qtype"] == "interview":
        self.assertIn(q["interview_role"], ROLE_SLUGS)

  def test_ports_advanced_coverage(self):
    adv = [q for q in QUESTIONS_PORTS_ADVANCED
           if q["topic"] == "network-ports-protocols" and q["difficulty"] >= 4]
    self.assertGreaterEqual(len(adv), 10, "advanced ports bank needs 10+ questions")
    self.assertTrue(any(q["difficulty"] == 5 for q in adv))
    kinds = {q["qtype"] for q in adv}
    self.assertGreaterEqual(len(kinds), 4, f"need mixed formats, got {kinds}")

  def test_interview_coverage(self):
    by_role: dict[str, int] = {}
    for q in QUESTIONS_INTERVIEW:
      by_role[q["interview_role"]] = by_role.get(q["interview_role"], 0) + 1
    self.assertEqual(set(by_role), ROLE_SLUGS)
    self.assertTrue(all(n >= 3 for n in by_role.values()))

  def test_scenarios(self):
    self.assertGreaterEqual(len(SCENARIOS), 6)
    for s in SCENARIOS:
      self.assertGreaterEqual(len(s["steps"]), 3, s["slug"])
      for st in s["steps"]:
        self.assertTrue(st["prompt"] and st.get("debrief"))
        if st.get("type") == "text":
          self.assertTrue(st["accept"])
        else:
          self.assertIn(st["correct_index"], range(len(st["options"])))

  def test_tracks(self):
    slugs = {t[0] for t in TOPICS}
    self.assertEqual(len(TRACKS), 8)
    for t in TRACKS:
      self.assertTrue(t["topics"])
      for s in t["topics"]:
        self.assertIn(s, slugs, t["slug"])

  def test_seed_rerun_adds_only_missing(self):
    import app.seed as seed_mod
    from tests.harness import make_test_db
    conn = make_test_db()
    self.addCleanup(conn.close)
    again = seed_mod.seed_conn(conn)
    self.assertEqual(again["lessons_added"], 0)
    self.assertEqual(again["questions_added"], 0)
    probe = {"topic": "tcp-udp", "qtype": "tf", "difficulty": 1,
             "prompt": "seed probe: TCP is connection-oriented.",
             "options": None, "answer_key": {"value": True}, "rubric": None,
             "explanation": "", "interview_role": ""}
    seed_mod.QUESTIONS_CORE.append(probe)
    try:
      third = seed_mod.seed_conn(conn)
    finally:
      seed_mod.QUESTIONS_CORE.remove(probe)
    self.assertEqual(third["questions_added"], 1)


if __name__ == "__main__":
  unittest.main()
