"""Server voice: provider shapes (mocked) + endpoint guards."""
import unittest

import httpx

from app.services.voice_provider import OpenAIVoice, VoiceError, get_voice_provider
from tests.harness import AppTestCase


class VoiceProviderTests(unittest.TestCase):
  def test_transcribe_shape(self):
    seen = {}

    def handler(request):
      seen["ct"] = request.headers["content-type"]
      return httpx.Response(200, json={"text": "hello there"})
    p = OpenAIVoice("k", "https://x.test/v1", transport=httpx.MockTransport(handler))
    self.assertEqual(p.transcribe(b"RIFF...", "a.webm"), "hello there")
    self.assertIn("multipart/form-data", seen["ct"])

  def test_transcribe_empty_and_error(self):
    p = OpenAIVoice("k", "https://x.test/v1",
                    transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"text": " "})))
    with self.assertRaises(VoiceError):
      p.transcribe(b"x")
    bad = OpenAIVoice("k", "https://x.test/v1",
                      transport=httpx.MockTransport(lambda r: httpx.Response(500, json={})))
    with self.assertRaises(VoiceError):
      bad.transcribe(b"x")

  def test_speak_shape(self):
    p = OpenAIVoice("k", "https://x.test/v1",
                    transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b"MP3")))
    self.assertEqual(p.speak("hi"), b"MP3")
    empty = OpenAIVoice("k", "https://x.test/v1",
                        transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b"")))
    with self.assertRaises(VoiceError):
      empty.speak("hi")

  def test_unconfigured_returns_none(self):
    self.assertIsNone(get_voice_provider("stt"))
    self.assertIsNone(get_voice_provider("tts"))


class VoiceEndpointTests(AppTestCase):
  def test_unavailable_without_provider(self):
    h = self.auth()
    r = self.client.post("/voice/transcribe", headers=h,
                         files={"file": ("a.webm", b"data")}, data={"kind": "answer"})
    self.assertEqual(r.status_code, 503)
    r = self.client.post("/voice/speak", headers=h, json={"text": "hi"})
    self.assertEqual(r.status_code, 503)

  def test_transcribe_validates_kind(self):
    h = self.auth()
    r = self.client.post("/voice/transcribe", headers=h,
                         files={"file": ("a.webm", b"data")}, data={"kind": "nope"})
    self.assertEqual(r.status_code, 400)


if __name__ == "__main__":
  unittest.main()
