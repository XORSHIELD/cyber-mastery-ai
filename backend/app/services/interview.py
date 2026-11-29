"""Interview follow-ups: probe the rubric gaps in the last answer."""
from __future__ import annotations

from .. import repositories as repo
from ..services import grading


def followup(conn, question_id: int, response: str,
             already_covered: list[str] | None = None) -> dict | None:
  """Grade a response against the question rubric and target the gaps.

  Returns newly/still-missing rubric labels plus a follow-up prompt, or
  None when the question is missing or has no rubric to probe.
  """
  q = repo.get_question(conn, question_id)
  if not q or not q.get("rubric"):
    return None
  g = grading.grade(q, response or "")
  items = (g.get("rubric_scores") or {}).get("items", {})
  already = set(already_covered or [])
  newly = sorted(label for label, pts in items.items() if pts > 0 and label not in already)
  covered = sorted(already | set(newly))
  labels = [item.get("label", f"point-{i + 1}") for i, item in enumerate(q["rubric"])]
  missing = [label for label in labels if label not in covered]
  if missing:
    lead = f"Good — you covered {', '.join(covered)}." if covered else "Let's dig deeper."
    prompt = f"{lead} Now explain: {missing[0]}."
  else:
    prompt = None
  return {"newly_covered": newly, "covered": covered, "still_missing": missing,
          "followup_prompt": prompt, "points": g["points"]}
