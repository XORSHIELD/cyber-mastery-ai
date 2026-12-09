"""Shared grading + scoring + progress pipeline for every question attempt."""
from __future__ import annotations

from datetime import date

from .. import repositories as repo
from ..services import academy_prog, adaptive, gamification, grading
from ..services.llm_provider import get_provider


def submit(conn, user: dict, mode: str, title: str, topic_id: int | None,
           answers: list[dict], duration_seconds: int = 0, meta: dict | None = None,
           llm_assist: bool = False) -> dict:
  meta = meta or {}
  provider = get_provider(conn) if llm_assist else None
  graded, earned, assists = [], 0.0, []
  for item in answers:
    q = repo.get_question(conn, item["question_id"])
    if not q:
      continue
    response = item.get("response", "")
    g = grading.grade(q, response)
    if provider is not None and q["qtype"] in {"short", "scenario", "troubleshooting", "interview"}:
      assist = provider.grade_assist(q, response, g)
      if assist:
        g = {**g, "points": assist["points"],
             "feedback": f"{g['feedback']} {assist['feedback']}".strip(),
             "correct": assist["points"] >= 0.7}
        assists.append({"question_id": q["id"], "provider": provider.name,
                        "points": assist["points"], "agree": assist.get("agree", True)})
    earned += g["points"]
    adaptive.record_result(conn, user["id"], q, g["points"] / g["max_points"])
    graded.append({
      "question_id": q["id"], "response": response, "points": round(g["points"], 2),
      "max_points": g["max_points"], "correct": g["correct"], "feedback": g["feedback"],
      "explanation": q.get("explanation", ""),
      "correct_answer": grading.correct_answer_text(q),
      "rubric_scores": g["rubric_scores"],
    })

  n = len(graded)
  pct = round(earned / n * 100, 1) if n else 0.0
  attempt = repo.create_attempt(conn, user["id"], mode, title, topic_id, meta)
  for g in graded:
    repo.add_answer(conn, attempt["id"], g["question_id"], g["response"], g["points"],
                    g["max_points"], g["correct"], g["feedback"], g["rubric_scores"],
                    next((a.get("time_seconds", 0) for a in answers
                          if a["question_id"] == g["question_id"]), 0))
  repo.finalize_attempt(conn, attempt["id"], n, round(earned, 2), pct, grading.band_for(pct),
                        duration_seconds)
  for a in assists:
    repo.log_ai_feedback(conn, user["id"], attempt["id"], a["question_id"],
                         a["provider"], a["points"], a["agree"])

  xp = gamification.xp_for_attempt(pct, mode, n)
  today = date.today().isoformat()
  streak = gamification.update_streak(user, today)
  user = repo.update_user(conn, user["id"], xp=int(user["xp"]) + xp,
                          streak_count=streak, streak_last_date=today)
  totals = repo.user_totals(conn, user["id"])
  progress_rows = repo.list_progress(conn, user["id"])
  badges = gamification.check_badges(conn, user, totals, progress_rows,
                                     pct if mode in {"exam", "track"} else None)
  badges += academy_prog.check_academy_badges(conn, user)
  if mode == "daily" and meta.get("day") and not repo.daily_done(conn, user["id"], meta["day"]):
    repo.mark_daily_done(conn, user["id"], meta["day"], attempt["id"], xp)
  if mode == "weekly" and meta.get("week"):
    from ..services.weekly import completion_key
    if not repo.daily_done(conn, user["id"], completion_key(meta["week"])):
      repo.mark_daily_done(conn, user["id"], completion_key(meta["week"]), attempt["id"], xp)

  certificate = None
  level = academy_prog.level_of(meta)
  if mode == "exam" and level is not None and pct >= 80:
    certificate = repo.issue_certificate(
      conn, user["id"], level, pct, attempt["id"])["verify_id"]

  return {
    "attempt_id": attempt["id"], "mode": mode, "score_pct": pct,
    "band": grading.band_for(pct), "correct_count": round(earned, 2),
    "num_questions": n, "duration_seconds": duration_seconds, "answers": graded,
    "recommendations": adaptive.recommendations(conn, user["id"]),
    "xp_earned": xp, "badges_earned": badges, "certificate": certificate,
  }
