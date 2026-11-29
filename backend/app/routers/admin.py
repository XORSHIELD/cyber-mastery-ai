"""Admin: stats, users, question management. Role-gated."""
from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from .. import repositories as repo
from ..database import get_db
from ..deps import require_admin
from ..schemas import AdminQuestionIn

router = APIRouter(prefix="/admin", tags=["admin"])


class QuestionPatch(BaseModel):
  qtype: str | None = None
  difficulty: int | None = None
  prompt: str | None = None
  options: list[str] | None = None
  answer_key: dict | None = None
  rubric: list[dict] | None = None
  explanation: str | None = None
  validated: int | None = None


@router.get("/stats")
def stats(admin: dict = Depends(require_admin),
          conn: sqlite3.Connection = Depends(get_db)):
  users = conn.execute("SELECT COUNT(*) c FROM users").fetchone()["c"]
  attempts = conn.execute("SELECT COUNT(*) c FROM attempts").fetchone()["c"]
  answers = conn.execute("SELECT COUNT(*) c FROM answers").fetchone()["c"]
  questions = repo.count_questions(conn)
  return {"users": users, "attempts": attempts, "answers": answers,
          "questions": questions, "recent_audit": repo.recent_audit(conn, 30)}


@router.get("/users")
def users(admin: dict = Depends(require_admin),
          conn: sqlite3.Connection = Depends(get_db)):
  out = []
  for u in repo.list_users(conn):
    u = dict(u)
    u.pop("password_hash", None)
    out.append(u)
  return out


@router.get("/questions")
def list_questions(topic_slug: str | None = None, validated: int | None = None,
                   admin: dict = Depends(require_admin),
                   conn: sqlite3.Connection = Depends(get_db)):
  topic_ids = None
  if topic_slug:
    topic = repo.get_topic_by_slug(conn, topic_slug)
    if not topic:
      raise HTTPException(status_code=404, detail="Unknown topic")
    topic_ids = [topic["id"]]
  rows = repo.query_questions(conn, topic_ids=topic_ids, limit=5000,
                              validated_only=validated != 0)
  if validated is not None:
    rows = [r for r in rows if r["validated"] == validated]
  return rows


@router.post("/questions", status_code=201)
def create_question(body: AdminQuestionIn, admin: dict = Depends(require_admin),
                    conn: sqlite3.Connection = Depends(get_db)):
  topic = repo.get_topic_by_slug(conn, body.topic_slug)
  if not topic:
    raise HTTPException(status_code=404, detail="Unknown topic")
  qid = repo.add_question(conn, topic["id"], body.qtype, body.difficulty, body.prompt,
                          body.options, body.answer_key, body.rubric,
                          body.explanation, "", "admin", body.validated)
  repo.log_audit(conn, "question.create", f"id={qid}", admin["id"])
  return repo.get_question(conn, qid)


@router.patch("/questions/{qid}")
def patch_question(qid: int, body: QuestionPatch, admin: dict = Depends(require_admin),
                   conn: sqlite3.Connection = Depends(get_db)):
  patch = {k: v for k, v in body.model_dump().items() if v is not None}
  q = repo.update_question(conn, qid, **patch) if patch else repo.get_question(conn, qid)
  if not q:
    raise HTTPException(status_code=404, detail="Question not found")
  repo.log_audit(conn, "question.update", f"id={qid}", admin["id"])
  return q


@router.delete("/questions/{qid}")
def delete_question(qid: int, admin: dict = Depends(require_admin),
                    conn: sqlite3.Connection = Depends(get_db)):
  if not repo.delete_question(conn, qid):
    raise HTTPException(status_code=404, detail="Question not found")
  repo.log_audit(conn, "question.delete", f"id={qid}", admin["id"])
  return {"deleted": qid}


class UserPatch(BaseModel):
  role: str | None = None
  level: str | None = None
  display_name: str | None = None


@router.patch("/users/{user_id}")
def patch_user(user_id: int, body: UserPatch, admin: dict = Depends(require_admin),
               conn: sqlite3.Connection = Depends(get_db)):
  if body.role is not None and body.role not in {"learner", "admin"}:
    raise HTTPException(status_code=400, detail="role must be learner or admin")
  if body.level is not None and body.level not in {"beginner", "intermediate", "advanced"}:
    raise HTTPException(status_code=400, detail="invalid level")
  if user_id == admin["id"] and body.role is not None and body.role != admin["role"]:
    raise HTTPException(status_code=400, detail="cannot change your own role")
  target = repo.get_user_by_id(conn, user_id)
  if not target:
    raise HTTPException(status_code=404, detail="User not found")
  patch = {k: v for k, v in body.model_dump().items() if v is not None}
  out = repo.update_user(conn, user_id, **patch) if patch else target
  repo.log_audit(conn, "user.update", f"id={user_id} {sorted(patch)}", admin["id"])
  return {k: out[k] for k in ("id", "email", "display_name", "role", "level")}


class TopicIn(BaseModel):
  slug: str
  title: str
  category: str
  description: str = ""
  level: str = "beginner"
  ord: int = 0


class TopicPatch(BaseModel):
  title: str | None = None
  category: str | None = None
  description: str | None = None
  level: str | None = None
  ord: int | None = None


@router.post("/topics", status_code=201)
def create_topic(body: TopicIn, admin: dict = Depends(require_admin),
                 conn: sqlite3.Connection = Depends(get_db)):
  if repo.get_topic_by_slug(conn, body.slug):
    raise HTTPException(status_code=409, detail="Topic slug already exists")
  topic = repo.upsert_topic(conn, body.slug, body.title, body.category,
                            body.description, body.ord, body.level)
  repo.log_audit(conn, "topic.create", body.slug, admin["id"])
  return topic


@router.patch("/topics/{slug}")
def patch_topic(slug: str, body: TopicPatch, admin: dict = Depends(require_admin),
                conn: sqlite3.Connection = Depends(get_db)):
  topic = repo.get_topic_by_slug(conn, slug)
  if not topic:
    raise HTTPException(status_code=404, detail="Unknown topic")
  merged = {**topic, **{k: v for k, v in body.model_dump().items() if v is not None}}
  out = repo.upsert_topic(conn, slug, merged["title"], merged["category"],
                          merged["description"], merged["ord"], merged["level"])
  repo.log_audit(conn, "topic.update", slug, admin["id"])
  return out


@router.delete("/topics/{slug}")
def delete_topic(slug: str, admin: dict = Depends(require_admin),
                 conn: sqlite3.Connection = Depends(get_db)):
  topic = repo.get_topic_by_slug(conn, slug)
  if not topic:
    raise HTTPException(status_code=404, detail="Unknown topic")
  if repo.topic_has_content(conn, topic["id"]):
    raise HTTPException(status_code=409,
                        detail="Topic still has lessons or questions; remove them first")
  repo.delete_topic(conn, slug)
  repo.log_audit(conn, "topic.delete", slug, admin["id"])
  return {"deleted": slug}


class LessonIn(BaseModel):
  topic_slug: str
  title: str
  body_md: str = ""
  key_points: list[str] = Field(default_factory=list)
  level: str = "beginner"
  ord: int = 0


class LessonPatch(BaseModel):
  title: str | None = None
  body_md: str | None = None
  key_points: list[str] | None = None
  level: str | None = None
  ord: int | None = None


@router.post("/lessons", status_code=201)
def create_lesson(body: LessonIn, admin: dict = Depends(require_admin),
                  conn: sqlite3.Connection = Depends(get_db)):
  topic = repo.get_topic_by_slug(conn, body.topic_slug)
  if not topic:
    raise HTTPException(status_code=404, detail="Unknown topic")
  lid = repo.add_lesson(conn, topic["id"], body.title, body.ord, body.body_md,
                        body.key_points, body.level)
  repo.log_audit(conn, "lesson.create", f"id={lid}", admin["id"])
  return repo.get_lesson(conn, lid)


@router.patch("/lessons/{lesson_id}")
def patch_lesson(lesson_id: int, body: LessonPatch, admin: dict = Depends(require_admin),
                 conn: sqlite3.Connection = Depends(get_db)):
  patch = {k: v for k, v in body.model_dump().items() if v is not None}
  lesson = repo.update_lesson(conn, lesson_id, **patch) if patch else repo.get_lesson(conn, lesson_id)
  if not lesson:
    raise HTTPException(status_code=404, detail="Lesson not found")
  repo.log_audit(conn, "lesson.update", f"id={lesson_id}", admin["id"])
  return lesson


@router.delete("/lessons/{lesson_id}")
def delete_lesson(lesson_id: int, admin: dict = Depends(require_admin),
                  conn: sqlite3.Connection = Depends(get_db)):
  if not repo.delete_lesson(conn, lesson_id):
    raise HTTPException(status_code=404, detail="Lesson not found")
  repo.log_audit(conn, "lesson.delete", f"id={lesson_id}", admin["id"])
  return {"deleted": lesson_id}


class TrackIn(BaseModel):
  slug: str
  name: str
  vendor: str = ""
  topic_slugs: list[str] = Field(default_factory=list)
  description: str = ""


class TrackPatch(BaseModel):
  name: str | None = None
  vendor: str | None = None
  topic_slugs: list[str] | None = None
  description: str | None = None


def _check_track_slugs(conn, slugs: list[str]) -> None:
  known = {t["slug"] for t in repo.list_topics(conn)}
  unknown = [s for s in slugs if s not in known]
  if unknown:
    raise HTTPException(status_code=400, detail=f"Unknown topic slugs: {unknown}")


@router.post("/tracks", status_code=201)
def create_track(body: TrackIn, admin: dict = Depends(require_admin),
                 conn: sqlite3.Connection = Depends(get_db)):
  if repo.get_track(conn, body.slug):
    raise HTTPException(status_code=409, detail="Track slug already exists")
  _check_track_slugs(conn, body.topic_slugs)
  repo.upsert_track(conn, body.slug, body.name, body.vendor, body.topic_slugs,
                    body.description)
  repo.log_audit(conn, "track.create", body.slug, admin["id"])
  return repo.get_track(conn, body.slug)


@router.patch("/tracks/{slug}")
def patch_track(slug: str, body: TrackPatch, admin: dict = Depends(require_admin),
                conn: sqlite3.Connection = Depends(get_db)):
  track = repo.get_track(conn, slug)
  if not track:
    raise HTTPException(status_code=404, detail="Unknown track")
  patch = {k: v for k, v in body.model_dump().items() if v is not None}
  if "topic_slugs" in patch:
    _check_track_slugs(conn, patch["topic_slugs"])
  merged = {**track, **patch}
  repo.upsert_track(conn, slug, merged["name"], merged["vendor"],
                    merged["topic_slugs"], merged["description"])
  repo.log_audit(conn, "track.update", slug, admin["id"])
  return repo.get_track(conn, slug)


@router.delete("/tracks/{slug}")
def delete_track(slug: str, admin: dict = Depends(require_admin),
                 conn: sqlite3.Connection = Depends(get_db)):
  if not repo.get_track(conn, slug):
    raise HTTPException(status_code=404, detail="Unknown track")
  repo.delete_track(conn, slug)
  repo.log_audit(conn, "track.delete", slug, admin["id"])
  return {"deleted": slug}


class DraftIn(BaseModel):
  topic_slug: str
  qtype: str = "mcq"
  difficulty: int = Field(default=2, ge=1, le=5)
  count: int = Field(default=3, ge=1, le=5)


@router.post("/questions/draft")
def draft_questions(body: DraftIn, admin: dict = Depends(require_admin),
                    conn: sqlite3.Connection = Depends(get_db)):
  from ..services import llm_provider as _llm
  topic = repo.get_topic_by_slug(conn, body.topic_slug)
  if not topic:
    raise HTTPException(status_code=404, detail="Unknown topic")
  if body.qtype not in _llm.DRAFTABLE_QTYPES:
    raise HTTPException(status_code=400,
                        detail=f"qtype must be one of {sorted(_llm.DRAFTABLE_QTYPES)}")
  provider = _llm.get_provider(conn)
  if provider is None:
    raise HTTPException(status_code=503,
                        detail="AI provider unavailable (no API key or disabled)")
  try:
    out = provider.draft_questions(topic["title"], body.qtype, body.difficulty,
                                   body.count)
  except _llm.LLMError as exc:
    raise HTTPException(status_code=502, detail=str(exc))
  return {**out, "topic_slug": body.topic_slug}


class SettingsPatch(BaseModel):
  ai_enabled: bool | None = None


@router.get("/settings")
def get_settings_view(admin: dict = Depends(require_admin),
                      conn: sqlite3.Connection = Depends(get_db)):
  from ..config import get_settings as _get
  from ..services import llm_provider as _llm
  cfg = _get()
  return {"ai_enabled": _llm.ai_enabled(conn),
          "openai_configured": cfg.llm_configured, "openai_model": cfg.OPENAI_MODEL}


@router.patch("/settings")
def patch_settings(body: SettingsPatch, admin: dict = Depends(require_admin),
                   conn: sqlite3.Connection = Depends(get_db)):
  if body.ai_enabled is not None:
    repo.set_setting(conn, "ai_enabled", "1" if body.ai_enabled else "0")
    repo.log_audit(conn, "settings.ai_enabled", str(body.ai_enabled), admin["id"])
  return {"ai_enabled": body.ai_enabled}


@router.get("/activity")
def activity(admin: dict = Depends(require_admin)):
  from ..services import activity as usage
  return usage.snapshot()
