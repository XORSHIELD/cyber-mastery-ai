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

  def test_match_exact_partial_blank_garbage(self):
    q = {"qtype": "match",
         "options": {"left": ["Port 22", "Port 53"],
                     "right": ["DNS", "SSH"]},
         "answer_key": {"pairs": {"0": 1, "1": 0}}}
    full = grade(q, "0:1,1:0")
    self.assertEqual(full["points"], 1.0)
    self.assertTrue(full["correct"])
    part = grade(q, "0:1,1:1")
    self.assertEqual(part["points"], 0.5)
    self.assertFalse(part["correct"])
    self.assertEqual(grade(q, "")["points"], 0.0)
    self.assertEqual(grade(q, "nonsense")["points"], 0.0)
    self.assertEqual(grade(q, "0:5,9:0")["points"], 0.0)
    self.assertEqual(correct_answer_text(q), "Port 22 → SSH; Port 53 → DNS")

  def test_match_tolerates_spacing_and_extras(self):
    q = {"qtype": "match",
         "options": {"left": ["a", "b"], "right": ["x", "y"]},
         "answer_key": {"pairs": {"0": 0, "1": 1}}}
    self.assertEqual(grade(q, " 0 : 0 , 1 : 1 ")["points"], 1.0)
    self.assertEqual(grade(q, "0:0")["points"], 0.5)

  def test_order_exact_partial_invalid(self):
    q = {"qtype": "order", "options": ["B", "C", "A"],
         "answer_key": {"order": [2, 0, 1]}}
    full = grade(q, "2,0,1")
    self.assertEqual(full["points"], 1.0)
    self.assertTrue(full["correct"])
    part = grade(q, "2,1,0")
    self.assertEqual(part["points"], 0.33)  # 1/3 positions right
    self.assertFalse(part["correct"])
    self.assertEqual(grade(q, "")["points"], 0.0)
    self.assertEqual(grade(q, "0,0,1")["points"], 0.0)  # dup, missing one
    self.assertEqual(grade(q, "a,b,c")["points"], 0.0)
    self.assertEqual(grade(q, "0,1,9")["points"], 0.0)  # out of range
    self.assertEqual(correct_answer_text(q), "A → B → C")

  def test_new_types_never_raise(self):
    for q in ({"qtype": "match"}, {"qtype": "order"},
              {"qtype": "match", "options": [], "answer_key": {"pairs": "xx"}},
              {"qtype": "order", "options": None, "answer_key": {}}):
      g = grade(q, "0:0")
      self.assertEqual(g["points"], 0.0)
      self.assertIsInstance(correct_answer_text(q), str)


if __name__ == "__main__":
  unittest.main()
