"""XORSHIELD Cyber Mastery AI — FastAPI entrypoint."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import repositories as repo
from .config import get_settings
from .database import connect, init_db
from .services import activity as usage
from .routers import academy, admin, attempts, auth, curriculum, daily, gamify, interview, progress, quiz, sims, tracks, tutor, voice
from .seed import seed

settings = get_settings()

app = FastAPI(
  title="XORSHIELD Cyber Mastery AI",
  version="1.0.0",
  description="REST API for the XORSHIELD cybersecurity learning platform: "
              "curriculum, adaptive quizzes, exams, tutoring, interviews, "
              "simulations, gamification, and analytics.",
  contact={"name": "XORSHIELD", "url": "https://github.com/XORSHIELD/cyber-mastery-ai"},
  license_info={"name": "Proprietary — all rights reserved"},
  openapi_tags=[
    {"name": "auth", "description": "Registration, login, profile, verification."},
    {"name": "curriculum", "description": "Topics and lessons."},
    {"name": "quiz", "description": "Adaptive question generation."},
    {"name": "attempts", "description": "Answer submission and grading reports."},
    {"name": "tutor", "description": "AI tutor chat."},
    {"name": "interview", "description": "Role-based interview coaching."},
    {"name": "daily", "description": "Daily and weekly challenges."},
    {"name": "tracks", "description": "Certification preparation tracks."},
    {"name": "progress", "description": "Dashboard analytics and reports."},
    {"name": "voice", "description": "Transcripts and server speech."},
    {"name": "admin", "description": "Administration (admin role required)."},
    {"name": "academy", "description": "Port & Protocol Mastery Academy."},
  ],
)
app.add_middleware(
  CORSMiddleware,
  allow_origins=settings.CORS_ORIGINS,
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

# ---- database-backed rate limiter (per client IP, per path group) ----
# Shared across workers/processes, unlike the old in-memory counter.
_RATE_LIMITS = {"/auth": (60, 60), "/tutor": (40, 60), "/attempts/submit": (120, 60)}


@app.middleware("http")
async def rate_limit_and_headers(request: Request, call_next):
  for prefix, (limit, window) in _RATE_LIMITS.items():
    if request.url.path.startswith(prefix):
      ip = request.client.host if request.client else "?"
      conn = connect()
      try:
        allowed = repo.rate_allowed(conn, ip, prefix, limit, window)
      finally:
        conn.close()
      if not allowed:
        usage.record(request.url.path, 429)
        return JSONResponse({"detail": "Rate limit exceeded, slow down."}, status_code=429)
  response = await call_next(request)
  usage.record(request.url.path, response.status_code)
  response.headers["X-Content-Type-Options"] = "nosniff"
  response.headers["X-Frame-Options"] = "DENY"
  response.headers["Referrer-Policy"] = "same-origin"
  return response


@app.on_event("startup")
def _startup() -> None:
  init_db()
  seed()


@app.get("/health")
def health():
  return {"status": "ok", "llm": "openai" if settings.llm_configured else "offline"}


@app.get("/")
def root():
  return {"app": "XORSHIELD Cyber Mastery AI", "docs": "/docs", "health": "/health"}


app.include_router(auth.router)
app.include_router(curriculum.router)
app.include_router(quiz.router)
app.include_router(attempts.router)
app.include_router(progress.router)
app.include_router(tutor.router)
app.include_router(voice.router)
app.include_router(interview.router)
app.include_router(sims.router)
app.include_router(daily.router)
app.include_router(tracks.router)
app.include_router(gamify.router)
app.include_router(admin.router)
app.include_router(academy.router)
