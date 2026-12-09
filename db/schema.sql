-- ============================================================================
-- XORSHIELD Cyber Mastery AI — canonical relational schema
-- ============================================================================
-- This file mirrors backend/app/database.py SCHEMA exactly (a test enforces
-- the table list stays in sync). For Postgres, apply the mechanical
-- derivation in database.pg_schema(): AUTOINCREMENT becomes an identity
-- column; everything else is already valid Postgres.
--
-- How the product's 19 data areas map onto these tables:
--   users, user profiles  -> users (profile columns live on the user row;
--                            a 1:1 side table would add joins, not integrity)
--   learning modules      -> topics.category (8 fixed values, enforced by test)
--   lessons, topics, questions, user answers, attempts -> own tables
--   answer options        -> questions.options (JSON; owned wholly by the row)
--   scores                -> attempts score columns (owned wholly by the row)
--   learning progress, weakness tracking, revision schedules
--                         -> progress (weak/misses/next_review per user+topic)
--   daily challenges      -> daily_completion (packs are deterministic; only
--                            completion is stored; weekly uses W-week keys)
--   achievements          -> badges + user_badges
--   interview sessions    -> attempts with mode=interview + meta.role
--   voice transcripts     -> transcripts
--   AI feedback           -> ai_feedback (audit trail for LLM grading assists)
--   administrator roles   -> users.role (learner/admin; RBAC enforced per route)
--
-- Every user-owned row carries user_id and every repository query scopes by
-- it; foreign keys are enforced (PRAGMA / Postgres) with cascading deletes
-- for owned children and SET NULL for nullable audit references.
-- ============================================================================

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  display_name TEXT NOT NULL DEFAULT '',
  role TEXT NOT NULL DEFAULT 'learner',
  level TEXT NOT NULL DEFAULT 'beginner',
  career_path TEXT NOT NULL DEFAULT '',
  xp INTEGER NOT NULL DEFAULT 0,
  streak_count INTEGER NOT NULL DEFAULT 0,
  streak_last_date TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  last_login TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS topics (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  ord INTEGER NOT NULL DEFAULT 0,
  level TEXT NOT NULL DEFAULT 'beginner'
);
CREATE TABLE IF NOT EXISTS lessons (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  ord INTEGER NOT NULL DEFAULT 0,
  body_md TEXT NOT NULL DEFAULT '',
  key_points TEXT NOT NULL DEFAULT '[]',
  level TEXT NOT NULL DEFAULT 'beginner'
);
CREATE TABLE IF NOT EXISTS questions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
  qtype TEXT NOT NULL,
  difficulty INTEGER NOT NULL DEFAULT 1,
  prompt TEXT NOT NULL,
  options TEXT NOT NULL DEFAULT 'null',
  answer_key TEXT NOT NULL,
  rubric TEXT NOT NULL DEFAULT 'null',
  explanation TEXT NOT NULL DEFAULT '',
  interview_role TEXT NOT NULL DEFAULT '',
  source TEXT NOT NULL DEFAULT 'seed',
  validated INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  mode TEXT NOT NULL,
  title TEXT NOT NULL DEFAULT '',
  topic_id INTEGER REFERENCES topics(id) ON DELETE SET NULL,
  num_questions INTEGER NOT NULL DEFAULT 0,
  correct_count REAL NOT NULL DEFAULT 0,
  score_pct REAL NOT NULL DEFAULT 0,
  band TEXT NOT NULL DEFAULT '',
  duration_seconds INTEGER NOT NULL DEFAULT 0,
  meta TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS answers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  user_response TEXT NOT NULL DEFAULT '',
  points REAL NOT NULL DEFAULT 0,
  max_points REAL NOT NULL DEFAULT 1,
  correct INTEGER NOT NULL DEFAULT 0,
  feedback TEXT NOT NULL DEFAULT '',
  rubric_scores TEXT NOT NULL DEFAULT 'null',
  time_seconds INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS progress (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
  seen INTEGER NOT NULL DEFAULT 0,
  correct REAL NOT NULL DEFAULT 0,
  accuracy REAL NOT NULL DEFAULT 0,
  mastery REAL NOT NULL DEFAULT 0,
  weak INTEGER NOT NULL DEFAULT 0,
  next_review TEXT NOT NULL DEFAULT '',
  last_practiced TEXT NOT NULL DEFAULT '',
  misses INTEGER NOT NULL DEFAULT 0,
  formats_seen TEXT NOT NULL DEFAULT '[]',
  PRIMARY KEY (user_id, topic_id)
);
CREATE TABLE IF NOT EXISTS badges (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  description TEXT NOT NULL DEFAULT '',
  xp_reward INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS user_badges (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  badge_id INTEGER NOT NULL REFERENCES badges(id) ON DELETE CASCADE,
  earned_at TEXT NOT NULL,
  PRIMARY KEY (user_id, badge_id)
);
CREATE TABLE IF NOT EXISTS daily_completion (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  day TEXT NOT NULL,
  attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  xp_earned INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (user_id, day)
);
CREATE TABLE IF NOT EXISTS scenarios (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  title TEXT NOT NULL,
  category TEXT NOT NULL DEFAULT '',
  briefing TEXT NOT NULL DEFAULT '',
  steps TEXT NOT NULL DEFAULT '[]',
  max_points REAL NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS tracks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  vendor TEXT NOT NULL DEFAULT '',
  topic_slugs TEXT NOT NULL DEFAULT '[]',
  description TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS transcripts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  attempt_id INTEGER REFERENCES attempts(id) ON DELETE SET NULL,
  kind TEXT NOT NULL DEFAULT 'answer',
  text TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  action TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS email_verifications (
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  code_hash TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS app_settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS ai_feedback (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  attempt_id INTEGER NOT NULL REFERENCES attempts(id) ON DELETE CASCADE,
  question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
  provider TEXT NOT NULL DEFAULT 'openai',
  points REAL NOT NULL DEFAULT 0,
  agree INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS protocols (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  port INTEGER UNIQUE NOT NULL,
  service TEXT NOT NULL,
  full_name TEXT NOT NULL DEFAULT '',
  transport TEXT NOT NULL DEFAULT 'TCP',
  category TEXT NOT NULL DEFAULT '',
  purpose TEXT NOT NULL DEFAULT '',
  how_it_works TEXT NOT NULL DEFAULT '',
  apps TEXT NOT NULL DEFAULT '[]',
  security TEXT NOT NULL DEFAULT '',
  vulns TEXT NOT NULL DEFAULT '',
  nmap TEXT NOT NULL DEFAULT '',
  wireshark TEXT NOT NULL DEFAULT '',
  hardening TEXT NOT NULL DEFAULT '',
  scenario TEXT NOT NULL DEFAULT '',
  memory_trick TEXT NOT NULL DEFAULT '',
  risk TEXT NOT NULL DEFAULT 'medium',
  port_note TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS flash_reviews (
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  port INTEGER NOT NULL,
  box INTEGER NOT NULL DEFAULT 0,
  next_review TEXT NOT NULL DEFAULT '',
  last_result TEXT NOT NULL DEFAULT '',
  last_review TEXT NOT NULL DEFAULT '',
  reviews INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (user_id, port)
);
CREATE TABLE IF NOT EXISTS certificates (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  level INTEGER NOT NULL,
  verify_id TEXT UNIQUE NOT NULL,
  score_pct REAL NOT NULL DEFAULT 0,
  attempt_id INTEGER REFERENCES attempts(id) ON DELETE SET NULL,
  issued_at TEXT NOT NULL,
  UNIQUE (user_id, level)
);
CREATE TABLE IF NOT EXISTS rate_hits (
  ip TEXT NOT NULL,
  bucket TEXT NOT NULL,
  window_start REAL NOT NULL DEFAULT 0,
  count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (ip, bucket)
);
CREATE INDEX IF NOT EXISTS idx_questions_topic ON questions(topic_id);
CREATE INDEX IF NOT EXISTS idx_attempts_user ON attempts(user_id);
CREATE INDEX IF NOT EXISTS idx_answers_attempt ON answers(attempt_id);
CREATE INDEX IF NOT EXISTS idx_lessons_topic ON lessons(topic_id);
CREATE INDEX IF NOT EXISTS idx_progress_user ON progress(user_id);
