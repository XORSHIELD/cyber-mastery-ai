"""Pydantic request/response contracts for the REST API."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


def _valid_email(v: str) -> str:
  v = v.strip().lower()
  if "@" not in v or "." not in v.split("@")[-1] or len(v) > 254:
    raise ValueError("Invalid email address")
  return v


class RegisterIn(BaseModel):
  email: str
  password: str = Field(min_length=8, max_length=128)
  display_name: str = Field(default="", max_length=80)
  level: Literal["beginner", "intermediate", "advanced"] = "beginner"
  career_path: str = Field(default="", max_length=40)

  _email = field_validator("email")(classmethod(lambda cls, v: _valid_email(v)))


class LoginIn(BaseModel):
  email: str
  password: str

  _email = field_validator("email")(classmethod(lambda cls, v: _valid_email(v)))


class TokenOut(BaseModel):
  access_token: str
  token_type: str = "bearer"


class RegisterOut(TokenOut):
  # How the verification code was delivered: "smtp" (emailed),
  # "console" (printed to the backend terminal — email not configured),
  # or "failed" (SMTP configured but the send failed; see email_detail).
  email_delivery: str = "console"
  email_detail: str | None = None


class UserOut(BaseModel):
  id: int
  email: str
  display_name: str
  role: str
  level: str
  career_path: str
  xp: int
  streak_count: int


class ProfileUpdateIn(BaseModel):
  display_name: str | None = Field(default=None, max_length=80)
  level: Literal["beginner", "intermediate", "advanced"] | None = None
  career_path: str | None = Field(default=None, max_length=40)


class TopicOut(BaseModel):
  id: int
  slug: str
  title: str
  category: str
  description: str
  level: str
  lesson_count: int = 0
  question_count: int = 0


class LessonOut(BaseModel):
  id: int
  topic_id: int
  title: str
  body_md: str
  key_points: list[str]
  level: str


class QuizGenIn(BaseModel):
  topic_slug: str | None = None
  track_slug: str | None = None
  difficulty: list[int] | None = None
  qtypes: list[str] | None = None
  count: int = Field(default=10, ge=1, le=50)
  include_revision: bool = True

  @field_validator("difficulty")
  @classmethod
  def _check_diff(cls, v):
    if v is not None and (not v or any(d < 1 or d > 5 for d in v)):
      raise ValueError("difficulty must be 1..5")
    return v


class QuestionOut(BaseModel):
  id: int
  topic_slug: str
  qtype: str
  difficulty: int
  prompt: str
  # Match questions carry {"left": [...], "right": [...]}; all other
  # choice formats carry a plain option list.
  options: list[str] | dict[str, list[str]] | None = None
  interview_role: str = ""


class AnswerIn(BaseModel):
  question_id: int
  response: str = Field(default="", max_length=8000)
  time_seconds: int = Field(default=0, ge=0, le=86400)


class SubmitIn(BaseModel):
  mode: Literal["practice", "exam", "daily", "weekly", "interview", "sim", "track", "memory"] = "practice"
  title: str = Field(default="", max_length=120)
  topic_slug: str | None = None
  answers: list[AnswerIn] = Field(min_length=1, max_length=100)
  duration_seconds: int = Field(default=0, ge=0, le=86400)
  meta: dict[str, Any] = Field(default_factory=dict)


class GradedAnswerOut(BaseModel):
  question_id: int
  response: str
  points: float
  max_points: float
  correct: bool
  feedback: str
  explanation: str
  correct_answer: str
  rubric_scores: dict[str, Any] | None = None


class AttemptReportOut(BaseModel):
  attempt_id: int
  mode: str
  score_pct: float
  band: str
  correct_count: float
  num_questions: int
  duration_seconds: int
  answers: list[GradedAnswerOut]
  recommendations: list[str]
  xp_earned: int
  badges_earned: list[str] = []
  certificate: str | None = None


class ChatIn(BaseModel):
  message: str = Field(min_length=1, max_length=4000)
  topic_slug: str | None = None
  exam_active: bool = False
  history: list[dict[str, str]] = Field(default_factory=list, max_length=20)


class ChatOut(BaseModel):
  reply_md: str
  provider: str
  check_question: dict[str, Any] | None = None


class TranscriptIn(BaseModel):
  kind: Literal["question", "answer"] = "answer"
  text: str = Field(min_length=1, max_length=8000)
  attempt_id: int | None = None


class ScenarioStepOut(BaseModel):
  index: int
  prompt: str
  artifact_md: str = ""
  options: list[str] | None = None
  points: float = 1


class ScenarioOut(BaseModel):
  slug: str
  title: str
  category: str
  briefing: str
  steps: list[ScenarioStepOut]
  max_points: float


class ProtocolOut(BaseModel):
  id: int
  port: int
  service: str
  full_name: str = ""
  transport: str = "TCP"
  category: str = ""
  purpose: str = ""
  how_it_works: str = ""
  apps: list[str] = []
  security: str = ""
  vulns: str = ""
  nmap: str = ""
  wireshark: str = ""
  hardening: str = ""
  scenario: str = ""
  memory_trick: str = ""
  risk: str = "medium"
  port_note: str = ""


class AcademyTopicRef(BaseModel):
  slug: str
  title: str
  description: str = ""
  level: str = "beginner"


class AcademyLevelOut(BaseModel):
  level: int
  title: str
  description: str = ""
  topics: list[AcademyTopicRef] = []


class AcademyRankOut(BaseModel):
  mastery: float
  rank: int
  title: str
  next_title: str | None = None
  next_at: float | None = None


class LeaderboardEntry(BaseModel):
  rank: int
  display_name: str
  xp: int
  accuracy: float
  questions: int
  level: str


class LeaderboardOut(BaseModel):
  scope: str
  total: int
  entries: list[LeaderboardEntry]


class LeaderboardMeOut(BaseModel):
  rank: int | None
  total: int
  entry: LeaderboardEntry | None


class FlashcardOut(BaseModel):
  port: int
  service: str
  full_name: str = ""
  category: str = ""
  box: int = 0
  reviews: int = 0
  next_review: str = ""


class FlashReviewIn(BaseModel):
  port: int = Field(ge=1, le=65535)
  result: Literal["know", "practice", "dontknow"]


class FlashReviewOut(BaseModel):
  port: int
  box: int
  next_review: str
  xp_earned: int


class FlashScheduleCard(BaseModel):
  port: int
  service: str
  full_name: str = ""
  category: str = ""
  box: int = 0
  reviews: int = 0
  next_review: str = ""
  last_result: str = ""


class FlashScheduleOut(BaseModel):
  due: int
  reviewed: int
  total: int
  boxes: dict[str, int] = {}
  cards: list[FlashScheduleCard] = []


class AcademyExamGenIn(BaseModel):
  level: int = Field(ge=1, le=6)
  count: int = Field(default=12, ge=5, le=30)


class AcademyExamStatus(BaseModel):
  level: int
  title: str
  attempts: int = 0
  best_score: float | None = None
  passed: bool = False
  certificate: str | None = None


class CertificateOut(BaseModel):
  level: int
  verify_id: str
  score_pct: float
  issued_at: str
  display_name: str = ""


class AcademyLevelReport(BaseModel):
  level: int
  title: str
  mastery: float
  topics: int
  best_exam: float | None = None
  passed: bool = False


class AcademyReportOut(BaseModel):
  mastery: float
  rank_title: str
  levels: list[AcademyLevelReport] = []
  exams_passed: int = 0
  certificates: list[CertificateOut] = []
  weak: list[str] = []
  strong: list[str] = []
  flash_due: int = 0
  flash_reviewed: int = 0


class AdminQuestionIn(BaseModel):
  topic_slug: str
  qtype: str
  difficulty: int = Field(ge=1, le=5)
  prompt: str = Field(min_length=4)
  options: list[str] | None = None
  answer_key: dict[str, Any]
  rubric: list[dict[str, Any]] | None = None
  explanation: str = ""
  validated: int = Field(default=1, ge=0, le=1)
