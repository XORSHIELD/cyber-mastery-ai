# Architecture — XORSHIELD Cyber Mastery AI

## 1. Analysis of the spec

The product is five systems in one: (a) curriculum + tutor, (b) question/exam
engine with scoring, (c) adaptive analytics, (d) practical simulations and
interview coaching, (e) accounts/admin. The offline-first decision shapes the
design: every AI behaviour has a deterministic local implementation, and the
LLM is a swappable provider behind one interface — so the app is fully usable
with no keys, and strictly better with `OPENAI_API_KEY` set.

## 2. Architecture

```text
                         ┌──────────────────────────────┐
                         │  Browser (Next.js + Tailwind) │
                         │  pages · voice · charts       │
                         └──────────────┬───────────────┘
                                        │ REST/JSON + JWT
                         ┌──────────────▼───────────────┐
                         │  FastAPI                     │
                         │  routers → services → repos  │
                         │  auth · rate limit · audit   │
                         └──┬────────────────────────┬──┘
              sqlite3/psycopg │                        │ HTTPS (optional)
         ┌────────────────────▼──────┐   ┌─────────────▼────────────┐
         │ SQLite (dev) / Postgres   │   │ OpenAI (tutor, grading,  │
         │ (prod) · Supabase-ready   │   │ drafting, voice) · SMTP  │
         └───────────────────────────┘   └──────────────────────────┘
```

Request flow: middleware (rate limit → usage log) → dependency auth →
router → service (domain logic) → repository (portable SQL) → database.
Background-free design: no workers or queues; every read is request-scoped.

Modularity: routers per domain; services hold grading/adaptive/tutor logic;
`llm_provider.py` is the only file that talks to an LLM; voice transcripts are
stored server-side while speech I/O stays in the browser.

## 3. Integrations

| Integration | Status | Env |
|---|---|---|
| OpenAI chat completions (tutor, grading assist) | optional, behind interface | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| Postgres / Supabase | supported via portable-SQL adapter, SQLite default | `DATABASE_URL` |
| Browser speech (STT/TTS) | built in, no keys | — |
| Server STT/TTS | OpenAI Whisper+TTS behind provider interface, 503 without key | `STT_PROVIDER`, `TTS_PROVIDER`, `OPENAI_API_KEY` |

## 4. Database schema

Users, Topics, Lessons, Questions (9 types, answer key + rubric JSON),
Attempts + UserAnswers (practice/exam/daily/interview/sim), Progress
(per-user/topic accuracy, mastery, spaced-repetition dates), Badges/UserBadges,
Scenarios, CertificationTracks, VoiceTranscripts, AuditLog. The operational
schema lives in `backend/app/database.py` (SQLite source, Postgres derived);
every statement lives in `backend/app/repositories.py`; user rows are always
scoped by `user_id`.

## 5. Folder structure

```text
backend/app/{routers,services,seed}  frontend/app/(pages) + components + lib
```

## 6. Design system

Light-first, dark-mode toggle. Surfaces: white / slate-50; ink: charcoal
slate-900; primary accent: cyan-600; secondary: blue-700; sparing deep-teal
for mastery states. Shield logo as inline SVG (no image asset). System font
stack; real type hierarchy; `prefers-reduced-motion` respected.

## 7. Milestones

Phase 1 foundation → Phase 2 learning engine → Phase 3 assessment →
Phase 4 voice/interview/adaptive → Phase 5 simulations → Phase 6 hardening.
This build delivers 1–6: Postgres support, production JWT enforcement,
shared rate limiting, Docker/CI, and 10+ questions per topic. Run the
production checklist in `docs/DEPLOYMENT.md` against real Postgres before
launch — the suite covers the Postgres adapter with a stub driver.

## 8. Technical limitations and chosen alternatives

- No live attack targets or lab VMs: practical training is guided,
  fully simulated scenarios — safer, cheaper, and sufficient for
  decision-making drills (see Simulations).
- No email infrastructure: forgot-password reset is not offered; users
  change passwords while signed in. Add a transactional-email provider
  before promising reset-by-email.
- No local Postgres/Docker at build time: the Postgres adapter is
  covered by stub-driver tests; run the DEPLOYMENT checklist against
  real Postgres before launch.
- No LLM key in dev/test: the offline engine is the default path and
  the LLM strictly enhances (grading floor rule); provider code is
  covered by mock-transport tests.
- Speech recognition only exists in Chromium browsers: server STT/TTS
  endpoints are implemented as the fallback interface; the UI degrades
  gracefully where recognition is absent.
- API usage counters are in-process (accurate single-worker): aggregate
  at the load balancer when scaling out.
- No migration framework: schema changes rebuild dev databases
  (delete + reseed); production starts from a fresh managed database.
- All lessons and questions are original: explicit non-affiliation
  disclaimers accompany every certification track.
