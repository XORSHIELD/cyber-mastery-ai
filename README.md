# XORSHIELD Cyber Mastery AI

Learn. Practise. Master. Defend.

An AI-powered cybersecurity learning and mastery platform: an interactive
tutor, a question/exam engine with scoring, practical SOC-style simulations,
an interview coach, gamification, and progress analytics — with original
lessons and questions (no copied content from any third-party platform).

## Stack

- Frontend: Next.js + React + TypeScript + Tailwind CSS (light-first UI, dark mode)
- Backend: Python + FastAPI (REST API)
- Database: SQLite for local dev; Postgres/Supabase via `DATABASE_URL` for prod
- AI: offline-first engine (coded bank + rubric grading + rules tutor);
  OpenAI API wired behind `OPENAI_API_KEY` when you want live LLM features
- Voice: browser Web Speech API by default (no keys); server STT/TTS optional

## Quickstart (local dev)

Prerequisites: Python 3.11+, Node.js 20+.

```powershell
# 1) Backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy ..\.env.example .env   # or set env vars yourself
python -m app.seed          # create tables + load original seed content
uvicorn app.main:app --reload --port 8000

# 2) Frontend (new terminal, from repo root)
cd frontend
npm install
copy ..\.env.example .env.local  # uses NEXT_PUBLIC_API_URL
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in a browser.
API docs: [http://localhost:8000/docs](http://localhost:8000/docs).

Create the first admin:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.create_admin --email you@example.com --password "pick-a-strong-password"
```

## Environment variables

See [.env.example](/.env.example). Required for core use: none (all features
run offline with defaults). Optional: `OPENAI_API_KEY` (live LLM tutoring),
`DATABASE_URL` (Postgres in production).

## Testing

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests
```

## Project map

```text
backend/    FastAPI app (auth, curriculum, quiz/exam/scoring, tutor,
            interview, sims, gamification, admin) + unittest suite
frontend/   Next.js app (dashboard, lessons, quiz, exams, tutor, voice,
            interview coach, simulations, admin)
db/         Canonical SQL schema (db/schema.sql) + seed JSON exports
docs/       Architecture, database schema, deployment notes
```

## Deployment outline

- Frontend: Vercel (`frontend/` as project root, `NEXT_PUBLIC_API_URL` set to
  the backend URL).
- Backend: any container host (Dockerfile in `backend/`), `DATABASE_URL`
  pointing at managed Postgres, `JWT_SECRET` set to a long random value.
- Full notes: [docs/DEPLOYMENT.md](/docs/DEPLOYMENT.md).

## Roadmap status

- [x] Phase 1 — Foundation (structure, brand, auth, DB, dashboard)
- [x] Phase 2 — Learning engine (topics, lessons, tutor, quizzes, grading)
- [x] Phase 3 — Assessment (timed exams, scoring, analytics, revision)
- [x] Phase 4 — Voice tutor, interview coach, adaptive learning (offline-first)
- [x] Phase 5 — Practical simulations (SOC/network/Linux/cloud scenarios)
- [x] Phase 6 — Production hardening (Postgres, JWT enforcement, shared
  rate limiting, Docker/CI), 10+ questions per topic (653 total),
  12 simulations across all 8 categories
