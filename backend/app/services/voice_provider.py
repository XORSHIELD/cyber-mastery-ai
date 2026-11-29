"""Server-side speech behind a provider interface.

Browsers use the free Web Speech API first (see frontend/lib/voice.ts); these
endpoints exist for browsers without speech recognition and for recorded
audio. Inactive unless STT_PROVIDER/TTS_PROVIDER=openai with OPENAI_API_KEY.
"""
from __future__ import annotations

import httpx

from ..config import get_settings

MAX_AUDIO_BYTES = 5_000_000


class VoiceError(Exception):
  pass


class OpenAIVoice:
  name = "openai"

  def __init__(self, api_key: str, base_url: str, transport=None):
    self.client = httpx.Client(
      base_url=base_url.rstrip("/"),
      headers={"Authorization": f"Bearer {api_key}"},
      timeout=60.0,
      transport=transport,
    )

  def transcribe(self, audio: bytes, filename: str = "audio.webm") -> str:
    try:
      resp = self.client.post(
        "/audio/transcriptions",
        files={"file": (filename, audio)},
        data={"model": "whisper-1"},
      )
      resp.raise_for_status()
      text = (resp.json().get("text") or "").strip()
    except (httpx.HTTPError, KeyError, ValueError) as exc:
      raise VoiceError(f"transcription failed: {exc}") from exc
    if not text:
      raise VoiceError("transcription returned no text")
    return text

  def speak(self, text: str, voice: str = "alloy") -> bytes:
    try:
      resp = self.client.post(
        "/audio/speech",
        json={"model": "tts-1", "input": text, "voice": voice,
              "response_format": "mp3"},
      )
      resp.raise_for_status()
    except httpx.HTTPError as exc:
      raise VoiceError(f"speech synthesis failed: {exc}") from exc
    if not resp.content:
      raise VoiceError("speech synthesis returned no audio")
    return resp.content


def get_voice_provider(kind: str = "stt", transport=None) -> OpenAIVoice | None:
  settings = get_settings()
  want = (settings.STT_PROVIDER if kind == "stt" else settings.TTS_PROVIDER).lower()
  if want != "openai" or not settings.llm_configured:
    return None
  return OpenAIVoice(settings.OPENAI_API_KEY, settings.OPENAI_BASE_URL,
                     transport=transport)
