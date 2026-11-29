# Deployment — XORSHIELD Cyber Mastery AI

No secrets live in the repo; every value below comes from environment
variables (see `.env.example`).

## Frontend (Vercel)

- Project root: `frontend/`
- Framework preset: Next.js
- Build command: `npm run build`
- Environment variable: `NEXT_PUBLIC_API_URL` = public backend URL
  (e.g. `https://api.example.com`). This is baked in at build time.

## Backend (any container host)

- Build context: `backend/` (see `backend/Dockerfile`)
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Required env: `ENV=production`, `JWT_SECRET` (long random value — boot
  refuses the dev default in production), `DATABASE_URL`
  (managed Postgres, e.g. Supabase:
  `postgresql://user:password@host:5432/xorshield`)
- Optional env: `OPENAI_API_KEY` (live LLM tutoring), `CORS_ORIGINS`
  (comma-separated, must include the frontend origin)
- Optional voice env: `STT_PROVIDER=openai` / `TTS_PROVIDER=openai` enable
  the server speech endpoints (`/voice/transcribe`, `/voice/speak`) for
  browsers without speech recognition; they return 503 without a key.
- Passwords: users change their own via Profile. Email-based
  forgot-password reset is intentionally not built in — it needs a
  transactional-email provider (tokens must never be returned in API
  responses); add one before promising reset-by-email.
- Email verification: registration sends a 6-digit code via SMTP when
  `SMTP_HOST`/`SMTP_USER`/`SMTP_PASSWORD` are set (any provider: SendGrid,
  Mailgun, Gmail app password); otherwise the code prints to the backend
  console for local development.

Generate a secret:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

The backend needs `psycopg[binary]` (already in `requirements.txt`) when
`DATABASE_URL` points at Postgres; plain SQLite dev installs nothing extra.

## Full stack (compose)

```powershell
$env:JWT_SECRET = "<long-random-value>"
docker compose up --build
```

Services: `db` (Postgres 16, healthy before backend starts), `backend`
(`:8000`, runs with `ENV=production`), `frontend` (`:3000`, API URL passed
as a build arg). Compose refuses to start without `JWT_SECRET` set.

## Database

- Local dev: SQLite file created automatically by `python -m app.seed`.
  There are no migrations: after pulling schema changes, delete the local
  `.db` file and re-seed to rebuild.
- Production: managed Postgres/Supabase via `DATABASE_URL`.
- Canonical DDL: `db/schema.sql` mirrors `backend/app/database.py` exactly
  (a test enforces this); Postgres uses the derived identity-column form.
- Content updates deploy by re-running the seed: it inserts only missing
  lessons/questions and never wipes users.

## Production checklist

After pointing `DATABASE_URL` at a real Postgres for the first time:

```powershell
cd backend
$env:DATABASE_URL = "postgresql://user:password@host:5432/xorshield"
python -m app.seed          # expect topics: 65, questions_added: 653
python -m unittest discover -s tests   # ApiTests run against temp SQLite DBs
```

Then start the API and confirm `/health`, `/topics`, and one
authenticated call (`POST /auth/register` + `GET /auth/me`).
