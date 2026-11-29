"""Voice transcripts + optional server speech (browsers use Web Speech first)."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from .. import repositories as repo
from ..database import get_db, rows_to_dicts
from ..deps import get_current_user
from ..schemas import TranscriptIn
from ..services import voice_provider as voice

router = APIRouter(tags=["voice"])


@router.post("/voice/transcripts", status_code=201)
def save_transcript(body: TranscriptIn, user: dict = Depends(get_current_user),
                    conn: sqlite3.Connection = Depends(get_db)):
  tid = repo.add_transcript(conn, user["id"], body.kind, body.text, body.attempt_id)
  return {"id": tid}


@router.get("/voice/transcripts")
def list_transcripts(user: dict = Depends(get_current_user),
                     conn: sqlite3.Connection = Depends(get_db)):
  return rows_to_dicts(conn.execute(
    "SELECT * FROM transcripts WHERE user_id = ? ORDER BY id DESC LIMIT 100",
    (user["id"],)).fetchall())


@router.post("/voice/transcribe", status_code=201)
async def transcribe(file: UploadFile = File(...), kind: str = Form("answer"),
                     user: dict = Depends(get_current_user),
                     conn: sqlite3.Connection = Depends(get_db)):
  if kind not in {"question", "answer"}:
    raise HTTPException(status_code=400, detail="kind must be question or answer")
  provider = voice.get_voice_provider("stt")
  if provider is None:
    raise HTTPException(status_code=503,
                        detail="Server transcription unavailable (set STT_PROVIDER=openai "
                               "with OPENAI_API_KEY, or use browser voice input)")
  audio = await file.read(voice.MAX_AUDIO_BYTES + 1)
  if len(audio) > voice.MAX_AUDIO_BYTES:
    raise HTTPException(status_code=413, detail="Audio file too large (max 5 MB)")
  if not audio:
    raise HTTPException(status_code=400, detail="Empty audio file")
  try:
    text = provider.transcribe(audio, file.filename or "audio.webm")
  except voice.VoiceError as exc:
    raise HTTPException(status_code=502, detail=str(exc))
  tid = repo.add_transcript(conn, user["id"], kind, text)
  return {"id": tid, "text": text}


class SpeakIn(BaseModel):
  text: str = Field(min_length=1, max_length=2000)
  voice: str = Field(default="alloy", max_length=40)


@router.post("/voice/speak")
def speak(body: SpeakIn, user: dict = Depends(get_current_user)):
  provider = voice.get_voice_provider("tts")
  if provider is None:
    raise HTTPException(status_code=503,
                        detail="Server speech unavailable (set TTS_PROVIDER=openai "
                               "with OPENAI_API_KEY, or use browser playback)")
  try:
    audio = provider.speak(body.text, body.voice)
  except voice.VoiceError as exc:
    raise HTTPException(status_code=502, detail=str(exc))
  return Response(content=audio, media_type="audio/mpeg")
