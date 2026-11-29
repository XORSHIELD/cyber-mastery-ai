"""LLM provider: mocked transport, offline default, score floor."""
import unittest

import httpx

from app.services.llm_provider import LLMError, OpenAIProvider, get_provider


def _ok(content: str) -> httpx.MockTransport:
  return httpx.MockTransport(
    lambda request: httpx.Response(200, json={"choices": [{"message": {"content": content}}]}))


class LLMTests(unittest.TestCase):
  def test_offline_by_default(self):
    self.assertIsNone(get_provider())

  def test_chat_and_error(self):
    p = OpenAIProvider("k", "m", "https://x.test/v1", transport=_ok("hello"))
    self.assertEqual(p.chat([{"role": "user", "content": "hi"}]), "hello")
    bad = OpenAIProvider("k", "m", "https://x.test/v1",
                         transport=httpx.MockTransport(lambda r: httpx.Response(500, json={})))
    with self.assertRaises(LLMError):
      bad.chat([{"role": "user", "content": "hi"}])

  def test_grade_assist_raise_never_lower(self):
    q = {"prompt": "What is DNS?"}
    offline = {"points": 0.5, "rubric_scores": {"earned": 1, "total": 2}}
    up = OpenAIProvider("k", "m", "https://x.test/v1",
                        transport=_ok('{"agree": true, "points": 1.0, "feedback": "great"}'))
    self.assertEqual(up.grade_assist(q, "answer", offline)["points"], 1.0)
    down = OpenAIProvider("k", "m", "https://x.test/v1",
                          transport=_ok('{"agree": false, "points": 0.0, "feedback": "bad"}'))
    self.assertEqual(down.grade_assist(q, "answer", offline)["points"], 0.5)  # floor holds
    broken = OpenAIProvider("k", "m", "https://x.test/v1",
                            transport=httpx.MockTransport(lambda r: httpx.Response(500, json={})))
    self.assertIsNone(broken.grade_assist(q, "answer", offline))

  def test_draft_questions_validates(self):
    import json as _json
    good = {"prompt": "P?", "difficulty": 2, "options": ["A", "B"],
            "answer_key": {"index": 1}, "explanation": "E"}
    bad = {"prompt": "", "difficulty": 9, "answer_key": {}}
    p = OpenAIProvider("k", "m", "https://x.test/v1",
                       transport=_ok(_json.dumps({"questions": [good, bad]})))
    out = p.draft_questions("TCP", "mcq", 2, count=2)
    self.assertEqual(len(out["drafts"]), 1)
    self.assertEqual(len(out["warnings"]), 1)
    self.assertEqual(out["drafts"][0]["answer_key"], {"index": 1})

  def test_draft_questions_failure(self):
    p = OpenAIProvider("k", "m", "https://x.test/v1",
                       transport=httpx.MockTransport(lambda r: httpx.Response(500, json={})))
    with self.assertRaises(LLMError):
      p.draft_questions("TCP", "mcq", 2)


if __name__ == "__main__":
  unittest.main()
