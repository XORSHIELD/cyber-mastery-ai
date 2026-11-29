"""Adaptive learning: per-topic progress, mastery, spaced repetition.

Mastery deliberately requires volume + consistency + format diversity — one
good exam never marks a topic mastered.
"""
from __future__ import annotations

import re
from datetime import date, timedelta

from .. import repositories as repo
from ..database import utcnow
from ..services import gamification

PASS_FRAC = 0.6


def _next_review(passed: bool, accuracy: float) -> str:
  if not passed:
    days = 1
  else:
    days = min(30, max(2, int(14 * accuracy)))
  return (date.today() + timedelta(days=days)).isoformat()


def record_result(conn, user_id: int, question: dict, points_frac: float) -> dict:
  topic_id = question["topic_id"]
  qtype = question.get("qtype", "short")
  prev = repo.get_progress(conn, user_id, topic_id) or {}
  seen = int(prev.get("seen", 0)) + 1
  correct = float(prev.get("correct", 0.0)) + max(0.0, min(1.0, points_frac))
  accuracy = correct / seen
  formats = set(prev.get("formats_seen", []) or [])
  formats.add(qtype)
  passed = points_frac >= PASS_FRAC
  misses = int(prev.get("misses", 0))
  misses = max(0, misses - 1) if passed else misses + 1
  weak = 1 if (seen >= 3 and accuracy < 0.6) else 0
  mastery = round(
    accuracy * 100 * min(1.0, seen / 15) * (0.7 + 0.3 * min(1.0, len(formats) / 3)), 1
  )
  repo.upsert_progress(
    conn, user_id, topic_id, seen=seen, correct=round(correct, 2),
    accuracy=round(accuracy, 3), mastery=mastery, weak=weak,
    next_review=_next_review(passed, accuracy), last_practiced=utcnow(),
    misses=misses, formats_seen=sorted(formats),
  )
  return {"seen": seen, "accuracy": round(accuracy, 3), "mastery": mastery, "weak": bool(weak)}


def recommendations(conn, user_id: int) -> list[str]:
  rows = repo.list_progress(conn, user_id)
  recs: list[str] = []
  today = date.today().isoformat()
  weak = sorted([r for r in rows if r["weak"]], key=lambda r: r["accuracy"])
  for r in weak[:3]:
    recs.append(f"Revise {r['topic_title']} — accuracy {r['accuracy'] * 100:.0f}% "
                f"over {r['seen']} questions. Do a focused practice set.")
  due = [r for r in rows if r["next_review"] and r["next_review"] <= today and not r["weak"]]
  for r in sorted(due, key=lambda r: r["next_review"])[:2]:
    recs.append(f"Spaced review due: {r['topic_title']} — a quick 5-question set keeps it fresh.")
  strong = [r for r in rows if r["mastery"] >= 80]
  if strong:
    best = max(strong, key=lambda r: r["mastery"])
    recs.append(f"Strongest area so far: {best['topic_title']} ({best['mastery']:.0f}% mastery).")
  if len(rows) < 3:
    recs.append("Try the Networking Fundamentals path next — it underpins everything else.")
  if not recs:
    recs.append("Keep going — complete a full practice set to unlock personalised guidance.")
  return recs[:5]


_MONTH_RE = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")


def monthly_report(conn, user_id: int, month: str | None = None) -> dict:
  """Month-in-review: attempts, scores, XP, activity, current weak/strong."""
  month = month or date.today().isoformat()[:7]
  m = _MONTH_RE.match(month)
  if not m:
    raise ValueError("month must be YYYY-MM")
  year, mon = int(m.group(1)), int(m.group(2))
  start = f"{month}-01"
  end = f"{year + 1}-01-01" if mon == 12 else f"{year}-{mon + 1:02d}-01"
  attempts = repo.list_attempts_in_range(conn, user_id, start, end)
  xp = sum(gamification.xp_for_attempt(a["score_pct"], a["mode"], a["num_questions"])
           for a in attempts)
  days = sorted({(a["created_at"] or "")[:10] for a in attempts if a["created_at"]})
  rows = repo.list_progress(conn, user_id)
  weak = sorted([r for r in rows if r["weak"]], key=lambda r: r["accuracy"])[:3]
  strong = sorted([r for r in rows if r["seen"] >= 3], key=lambda r: r["mastery"],
                  reverse=True)[:3]
  avg = round(sum(a["score_pct"] for a in attempts) / len(attempts), 1) if attempts else 0.0
  return {
    "month": month, "attempts": len(attempts),
    "questions": sum(a["num_questions"] for a in attempts),
    "avg_score": avg, "xp_earned": xp, "active_days": len(days),
    "weak": [{"slug": r["topic_slug"], "title": r["topic_title"],
              "accuracy": r["accuracy"]} for r in weak],
    "strong": [{"slug": r["topic_slug"], "title": r["topic_title"],
                "mastery": r["mastery"]} for r in strong],
  }
