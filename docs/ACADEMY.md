# Port & Protocol Mastery Academy — integration plan

**Module:** PORT & PROTOCOL MASTERY ACADEMY
**Tagline:** Understand the Network. Master the Protocols. Think Like a
Cybersecurity Professional.
**Rule:** integrate into the existing LMS; never rebuild, replace, or break
existing functionality. New tables/routers/pages are additive only.

## How the spec maps onto the LMS

| Spec section | Verdict | Reused system | New work |
|---|---|---|---|
| 2 Main dashboard | Extend | `GET /progress/overview`, `GET /daily` | `/academy` page, academy progress math |
| 3 Curriculum L1–L6 | Map | Existing topics/lessons | `ACADEMY_LEVELS` map (levels → topic slugs) |
| 3 Level 2 port KB | New table | — | `protocols` table + seed + `/academy/protocols` API |
| 4 Lesson engine (simple/technical/expert) | Extend | Lessons (`body_md`, `level`) | Rendering tabs in academy lesson view (Phase 5) |
| 5 Q&A engine | Reuse | Quiz generator, exams, grading + explanations | Academy presets (topic + difficulty), match/order formats (later) |
| 6 Retention | Reuse + extend | Missed requeue, `next_review`, weak flags | Flashcards + timed memory challenge (Phase 3) |
| 7 Gamification | Extend | XP, streaks, badges, levels | Academy ranks (10) + academy badges (10) (Phase 2) |
| 8 Leaderboard | New | `users.xp`, attempts (server-side) | Ranked queries: global/weekly/monthly (Phase 2) |
| 9 Daily challenges | Reuse | Daily/weekly packs | Academy-flavoured packs via topic filter (Phase 3) |
| 10 Practical labs | Reuse | Sims engine (briefing + steps + grading) | Networking lab scenarios (Phase 4) |
| 11 Exams + certificates | Extend | Exam mode, attempt reports (80% band exists) | Per-level exams, `certificates` table + verify IDs (Phase 4) |
| 12 AI tutor | Reuse | Tutor chat + topic context + check questions | Academy tutor presets (no new backend) |
| 13 Analytics | Reuse | Overview, weak/strong, trends, monthly | Academy-scoped report view (Phase 4) |
| 14 UX | Follow | Tailwind, light-first theme, ThemeToggle | Academy pages follow the same tokens |
| 15 Implementation | Follow | Portable-SQL repos, seed loader, `db/schema.sql` mirror | Same conventions for every addition |

Question formats the engine already grades: mcq, tf, fill, short,
scenario, troubleshooting, command, decision, interview. Match/ordering
formats are explicitly deferred — they need a new grader, not a hack.

## Phases

- [x] **Phase 1 — Foundation.** `protocols` KB table + starter seed (12 core
  ports, 14-field structure, expandable), `ACADEMY_LEVELS` curriculum map,
  public `/academy/*` API, `/academy` dashboard, protocol library + detail
  pages, nav entry, tests.
- [x] **Phase 2 — Ranks, badges, leaderboard.** 10 academy ranks
  (Network Rookie → Network Master) from academy mastery, 10 academy badges
  + award rules on the submit pipeline, `GET /academy/leaderboard`
  (global/weekly/monthly, server-side scores), `/academy/leaderboard` UI,
  dashboard rank + position widgets.
- [x] **Phase 3 — Memory engine.** Flashcards API + UI (know/practice/don't
  know), 60-second memory sprint (`mode=memory`, server-graded, fresh
  questions per run), spaced-repetition schedule surfaced per protocol
  (`GET /academy/schedule`: due count, per-box counts, 1/3/7/14/30-day
  boxes) on the flashcards page.
- [x] **Phase 4 — Labs, exams, certificates.** 10 networking labs as sims
  scenarios (`Academy Lab` category, permission warning in Lab 01),
  per-level exams (12 questions, 60s each, 80% pass, server-graded),
  `certificates` table with unique `XS-` verify IDs + public verification
  endpoint + UI, academy analytics report; sim completion now pays the XP
  the leaderboard already counted.
- [x] **Phase 5 — Content expansion.** All 40 spec Level 2 ports plus 12
  extra registered ports (52-entry KB), 38 L3–L5 protocol lessons and L6
  lessons with ASCII packet-flow diagrams (fenced-code lesson rendering),
  simple/technical/expert lesson tabs, match/ordering question formats
  with a dedicated partial-credit grader + seed bank + inputs.

## Academy curriculum (levels → topic slugs)

Served by `GET /academy/curriculum`; the frontend never hardcodes it.

- **L1 Networking Foundations:** networking-fundamentals, tcpip-model,
  osi-model, ip-subnetting, tcp-udp
- **L2 Well-Known Ports:** network-ports-protocols, dns-dhcp-http
- **L3 Application-Layer Protocols:** dns-dhcp-http, network-ports-protocols,
  wireshark-packets
- **L4 Transport & Network Protocols:** tcp-udp, ip-subnetting, tcpip-model
- **L5 Security & Authentication:** encryption-crypto, auth-authz,
  firewalls-network-security
- **L6 Advanced Networking:** wireshark-packets, firewalls-network-security,
  network-ports-protocols

## Conventions for academy work

- Public reads stay public (like `/topics`); anything scored or personal
  requires auth and validates server-side.
- Repositories own all SQL (portable: `?`, `RETURNING id`, `ON CONFLICT`).
- Seed additions are idempotent (insert-missing-only) and counted in the
  seed report; `db/schema.sql` mirrors every table (a test enforces it).
- No duplicate auth, users, XP, or scoring paths — extend the existing ones.
