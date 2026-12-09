"""AI tutor: structured 5-step teaching, offline-first with LLM upgrade.

Offline path teaches from the real lesson bank (never hallucinated), then
attaches a genuine check question. Exam mode never reveals answers.
"""
from __future__ import annotations

from .. import repositories as repo
from ..services import grading
from . import llm_provider as llm

GREETING = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}


def respond(conn, user: dict, message: str, topic_slug: str | None = None,
            exam_active: bool = False, history: list[dict] | None = None,
            use_llm: bool = True, provider=None) -> dict:
  msg = message.strip()
  if exam_active:
    return {"reply_md": (
      "You're in an exam, so I can't answer content questions right now — "
      "that would spoil your score. General technique: read each scenario "
      "twice, eliminate obviously wrong options first, and for written answers "
      "state the concept, then the reason. I'm here for a full debrief the "
      "moment you submit."),
      "provider": "guard", "check_question": None}

  if use_llm:
    live = provider if provider is not None else llm.get_provider(conn)
    if live is not None:
      try:
        return {"reply_md": _live_reply(conn, user, msg, topic_slug, history or [], live),
                "provider": "openai", "check_question": None}
      except llm.LLMError:
        pass  # fall through to the offline tutor

  topic = None
  score = 0
  if topic_slug:
    topic = repo.get_topic_by_slug(conn, topic_slug)
    score = 99 if topic else 0
  if topic is None:
    topic, score = _find_topic(conn, msg)
  if topic is None:
    return {"reply_md": _orientation(conn, msg), "provider": "offline", "check_question": None}
  lessons = repo.list_lessons(conn, topic["id"])
  style = "advanced" if _wants(msg, ("advanced", "deep", "expert", "technical detail")) else \
          "simple" if _wants(msg, ("simple", "eli5", "beginner", "easy", "simplify")) else \
          user.get("level", "beginner")
  reply = _teach(topic, lessons, style, user.get("display_name", "") or "there")
  if score == 2:
    reply = (f"I read this as a question about {topic['title']} — tell me if "
             f"you meant something else.\n\n{reply}")
  check = _pick_check(conn, user["id"], topic["id"])
  return {"reply_md": reply, "provider": "offline", "check_question": check}


def _wants(msg: str, words) -> bool:
  m = grading.normalize(msg)
  return any(w in m for w in words)


def _stem(word: str) -> str:
  return word[:-1] if len(word) > 4 and word.endswith("s") else word


def _find_topic(conn, message: str):
  m = grading.normalize(message)
  if not m or m in GREETING or len(m) < 4:
    return None, 0
  best, best_score = None, 0
  toks = set(m.split())
  stems = {_stem(t) for t in toks}
  for t in repo.list_topics(conn):
    hay = grading.normalize(f"{t['title']} {t['slug']} {t['description']}")
    score = sum(1 for tok in m.split() if len(tok) > 3 and tok in hay)
    if t["slug"].replace("-", " ") in m:
      score += 3
    # Acronyms (tcp, udp, dns, ip) are too short for the token rule above,
    # so match slug parts as whole words: "teach me TCP vs UDP" -> tcp-udp.
    # Stemmed comparison also catches firewall/firewalls-style mismatches.
    parts = [p for p in t["slug"].split("-") if len(p) >= 2]
    score += sum(2 for p in parts if p in toks or _stem(p) in stems)
    if score > best_score:
      best, best_score = t, score
  if best_score < 2:
    return None, 0
  return best, best_score


def _teach(topic: dict, lessons: list[dict], style: str, name: str) -> str:
  intro = topic["description"] or topic["title"]
  if lessons:
    core = lessons[0]
    body = core["body_md"]
    points = core["key_points"] or []
  else:
    body, points = f"### {topic['title']}\n\nFull lesson content for this topic is being expanded — the quiz bank and tutor drills below already work.", []
  depth = {"beginner": "I'll keep this jargon-light.",
           "simple": "I'll keep this jargon-light with an everyday analogy.",
           "intermediate": "I'll assume basic IT fluency.",
           "advanced": "I'll go deep, including edge cases."}.get(style, "")
  example = _example_for(topic["slug"], topic["category"])
  parts = [
    f"## {topic['title']}",
    f"Hey {name} — {depth}",
    f"### 1. The concept\n{intro}",
    f"### 2. How it works\n{body}",
    f"### 3. Practical example\n{example}",
    "### 4. Why it matters in real security work",
    _relevance_for(topic["category"]),
  ]
  if points:
    detail = "\n".join(f"- {p}" for p in points[: (8 if style == 'advanced' else 4)])
    parts.append(f"### Key points to remember\n{detail}")
  parts.append("### 5. Check yourself\nAnswer the check question below, then ask me anything — "
               "including simpler or deeper follow-ups.")
  return "\n\n".join(parts)


def _example_for(slug: str, category: str = "") -> str:
  examples = {
    "network-ports-protocols": "Your browser reaches this site over TCP port 443 (HTTPS). An Nmap scan showing 22/ssh, 80/http and 3389/rdp open tells an analyst exactly which services to harden or investigate.",
    "tcp-udp": "Loading a webpage uses TCP (reliable, ordered). A video call prefers UDP (fast, loss-tolerant) — a dropped frame beats a frozen call.",
    "dns-dhcp-http": "You type `intranet.local`; DNS resolves it to an IP, DHCP gave your machine that IP this morning, and HTTP carries the page. SOC analysts read these three logs daily.",
    "ip-subnetting": "An alert says `10.4.7.200/24` is scanning. The /24 tells you the whole `10.4.7.0–255` range is the suspect's local subnet — your containment boundary.",
    "firewalls-network-security": "A firewall rule `deny tcp from any to db-subnet port 3306` is the difference between a leaked web server and a leaked database.",
  }
  if slug in examples:
    return examples[slug]
  by_category = {
    "Foundations": "A phished password alone opens nothing when MFA is enforced — one control, correctly applied, defeats the most common attack chain there is.",
    "Networking": "An alert naming `10.4.7.200:445` tells you the host, the subnet, and the SMB service in one line — fluency here turns triage from minutes into seconds.",
    "Operating Systems": "A web upload failing with 'permission denied' is usually a directory owned by root instead of the app user — `ls -la` diagnoses it before any reinstall is attempted.",
    "Security Operations": "Three failed logins for one account at 3am becomes an incident when the fourth succeeds from a new country — correlation turns noise into a story.",
    "Offensive Security": "Changing `/invoices/1234` to `/invoices/1235` and seeing another customer's data proves a broken-access bug in seconds — no exploit framework required.",
    "Cloud Security": "One world-readable storage bucket has leaked millions of records more than once — the fix is a single policy, the lesson is guardrails over vigilance.",
    "Governance & Risk": "'SMBv1 on 40 hosts' becomes fundable as 'ransomware spreads to file shares within hours; patching costs two days' — risk language moves budgets.",
    "Advanced & Emerging": "A support chatbot that acts on instructions hidden in a pasted webpage shows why retrieved content must be treated as hostile data, never trusted orders.",
  }
  return by_category.get(category, "Picture yourself on shift: the concept above is the lens you use to read logs, question alerts, and decide what to do first.")


def _relevance_for(category: str) -> str:
  return {
    "Networking": "Every alert has an IP, a port and a protocol. Analysts who read these fluently triage in seconds; those who don't escalate everything.",
    "Security Operations": "This is daily SOC craft: detect, understand scope, contain, recover — and write it up so it doesn't recur.",
    "Operating Systems": "Servers and endpoints are where evidence lives. Command-line fluency turns a 2-hour hunt into a 10-minute one.",
    "Offensive Security": "You can't defend what you can't attack on paper. Ethical-hacking thinking sharpens every defensive decision.",
    "Cloud Security": "One misconfigured bucket or role has caused billion-record breaches. Cloud defaults are the new perimeter.",
    "Governance & Risk": "Frameworks turn security from heroics into a repeatable business process auditors and boards trust.",
  }.get(category, "Employers test exactly this in interviews and on the job — master it and you stand out.")


def _pick_check(conn, user_id: int, topic_id: int) -> dict | None:
  # Match/order questions need their rich inputs, so checks stay simple.
  pool = [q for q in repo.query_questions(conn, topic_ids=[topic_id],
                                          difficulties=[1, 2], limit=50)
          if q["qtype"] not in {"match", "order"}]
  if not pool:
    pool = [q for q in repo.query_questions(conn, topic_ids=[topic_id], limit=50)
            if q["qtype"] not in {"match", "order"}]
  if not pool:
    return None
  recent = set(repo.recent_question_ids(conn, user_id, limit=200))
  fresh = [q for q in pool if q["id"] not in recent] or pool
  q = fresh[0]
  slug_row = conn.execute("SELECT slug FROM topics WHERE id = ?", (topic_id,)).fetchone()
  return {"id": q["id"], "topic_slug": slug_row["slug"] if slug_row else "",
          "qtype": q["qtype"], "difficulty": q["difficulty"], "prompt": q["prompt"],
          "options": q.get("options"), "interview_role": q.get("interview_role", "")}


def _orientation(conn, msg: str) -> str:
  cats = sorted({t["category"] for t in repo.list_topics(conn)})
  return (
    "I'm your cybersecurity instructor. Ask me about any topic — for example "
    "\"teach me TCP vs UDP\", \"explain DNS simply\", or \"quiz me on Linux permissions\".\n\n"
    f"**Areas I cover:** {', '.join(cats)}.\n\n"
    "Tip: open any lesson and hit *Ask the tutor* for teaching tuned to your level."
  )


def _live_reply(conn, user, msg, topic_slug, history, provider) -> str:
  context = f"Learner level: {user.get('level')}. Career interest: {user.get('career_path') or 'generalist'}."
  if topic_slug:
    topic = repo.get_topic_by_slug(conn, topic_slug)
    if topic:
      lessons = repo.list_lessons(conn, topic["id"])
      snippet = (lessons[0]["body_md"] if lessons else "")[:1500]
      context += f"\nCurrent topic: {topic['title']}.\nLesson reference:\n{snippet}"
  messages = [{"role": "system", "content": llm.INSTRUCTOR_SYSTEM + "\n" + context}]
  for h in history[-8:]:
    if h.get("role") in {"user", "assistant"} and h.get("content"):
      messages.append({"role": h["role"], "content": h["content"][:1500]})
  messages.append({"role": "user", "content": msg})
  return provider.chat(messages)
