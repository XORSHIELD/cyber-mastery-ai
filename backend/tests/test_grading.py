"""Grading engine: bands, closed types, rubric tolerance."""
import unittest

from app.services.grading import band_for, correct_answer_text, grade


def mcq(idx=1):
  return {"qtype": "mcq", "options": ["A", "B", "C"], "answer_key": {"index": idx}}


class GradingTests(unittest.TestCase):
  def test_bands(self):
    self.assertEqual(band_for(100), "Outstanding — Mastered")
    self.assertEqual(band_for(90), "Outstanding — Mastered")
    self.assertEqual(band_for(89.9), "Very Good — Strong Knowledge")
    self.assertEqual(band_for(80), "Very Good — Strong Knowledge")
    self.assertEqual(band_for(70), "Good — Developing")
    self.assertEqual(band_for(50), "Average — Needs Revision")
    self.assertEqual(band_for(49.9), "Weak — Relearning Required")
    self.assertEqual(band_for(0), "Weak — Relearning Required")

  def test_mcq_accepts_text_number_letter(self):
    for resp in ("B", "b", "2", "b)"):
      g = grade(mcq(), resp)
      self.assertTrue(g["correct"], resp)
    self.assertFalse(grade(mcq(), "C")["correct"])
    self.assertFalse(grade(mcq(), "")["correct"])

  def test_tf(self):
    q = {"qtype": "tf", "answer_key": {"value": True}}
    self.assertTrue(grade(q, "True")["correct"])
    self.assertTrue(grade(q, "yes")["correct"])
    self.assertFalse(grade(q, "False")["correct"])
    self.assertFalse(grade(q, "maybe")["correct"])

  def test_fill_normalizes(self):
    q = {"qtype": "fill", "answer_key": {"answers": ["DMZ", "demilitarized zone"]}}
    self.assertTrue(grade(q, "dmz")["correct"])
    self.assertTrue(grade(q, "Demilitarized Zone!")["correct"])
    self.assertFalse(grade(q, "VPN")["correct"])

  def test_symbol_answers(self):
    sym = {"qtype": "mcq", "options": [">", ">>", "|", "&"], "answer_key": {"index": 1}}
    self.assertTrue(grade(sym, ">>")["correct"])
    self.assertFalse(grade(sym, ">")["correct"])
    self.assertFalse(grade(sym, "")["correct"])
    fill = {"qtype": "fill", "answer_key": {"answers": ["$", "dollar"]}}
    self.assertTrue(grade(fill, "$")["correct"])
    self.assertTrue(grade(fill, "dollar")["correct"])
    self.assertFalse(grade(fill, "")["correct"])

  def test_command_exact_partial_wrong(self):
    q = {"qtype": "command",
         "answer_key": {"commands": ["ss -tulpn"], "tokens": ["ss", "tulpn"]}}
    self.assertEqual(grade(q, "ss -tulpn")["points"], 1.0)
    self.assertEqual(grade(q, "`ss -tulpn`")["points"], 1.0)
    partial = grade(q, "ss -tln")["points"]
    self.assertGreater(partial, 0)
    self.assertLess(partial, 1.0)
    self.assertEqual(grade(q, "rm -rf /")["points"], 0.0)

  def test_rubric_tolerates_wording(self):
    q = {"qtype": "short", "prompt": "Explain CIA.",
         "answer_key": {"summary": "C/I/A."},
         "rubric": [
           {"label": "three legs", "weight": 1,
            "concepts": ["confidentiality", "integrity", "availability"]},
           {"label": "examples", "weight": 1,
            "concepts": ["ransomware", "leak", "outage", "ddos"]}]}
    full = grade(q, "Confidentiality stops leaks, integrity stops tampering, availability stops outages like DDoS.")
    self.assertTrue(full["correct"])
    self.assertEqual(full["points"], 1.0)
    part = grade(q, "Confidentiality is about secrecy.")
    self.assertEqual(part["points"], 0.5)
    self.assertIn("Missing", part["feedback"])
    self.assertFalse(grade(q, "")["correct"])

  def test_correct_answer_text(self):
    self.assertEqual(correct_answer_text(mcq()), "B")
    self.assertEqual(correct_answer_text({"qtype": "tf", "answer_key": {"value": False}}), "False")
    self.assertEqual(correct_answer_text(
      {"qtype": "short", "answer_key": {"summary": "S"}, "explanation": "E"}), "S")


if __name__ == "__main__":
  unittest.main()
