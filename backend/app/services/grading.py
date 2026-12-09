"""Grading engine.

Closed types (mcq/tf/fill/command/decision) use normalized exact matching.
Open types (short/scenario/troubleshooting/interview) use concept rubrics: an
item scores when ANY of its concept phrases appears, so technically valid
alternative wording is never marked wrong for phrasing alone.
Short concepts (port numbers like "22") match on whole-word boundaries, so
they score without ever matching inside longer words.
"""
from __future__ import annotations

import re

BANDS = [
  (90, "Outstanding — Mastered"),
  (80, "Very Good — Strong Knowledge"),
  (70, "Good — Developing"),
  (50, "Average — Needs Revision"),
  (0, "Weak — Relearning Required"),
]

_NON_ALNUM = re.compile(r"[^a-z0-9]+")
_WS = re.compile(r"\s+")


def band_for(pct: float) -> str:
  for cutoff, label in BANDS:
    if pct >= cutoff:
      return label
  return BANDS[-1][1]


def normalize(text: str) -> str:
  return _NON_ALNUM.sub(" ", str(text or "").lower()).strip()


def normalize_ws(text: str) -> str:
  return _WS.sub(" ", str(text or "").strip())


_TRUE = {"true", "t", "yes", "y", "1"}
_FALSE = {"false", "f", "no", "n", "0"}


def _grade_mcq(question: dict, response: str) -> tuple[float, str]:
  key = question.get("answer_key") or {}
  options = question.get("options") or []
  target_idx = key.get("index")
  target_val = ""
  if target_idx is not None and isinstance(target_idx, int) and 0 <= target_idx < len(options):
    target_val = normalize(options[target_idx])
  elif key.get("value") is not None:
    target_val = normalize(key.get("value", ""))
  r = normalize(response)
  if isinstance(target_idx, int) and 0 <= target_idx < len(options):
    # Symbol-only answers (>>, $) normalize to nothing; compare raw text.
    if normalize_ws(response) and normalize_ws(response) == normalize_ws(options[target_idx]):
      return 1.0, "Correct."
  if not r:
    return 0.0, "No answer given."
  if isinstance(target_idx, int):
    if r in {str(target_idx + 1), chr(ord("a") + target_idx)}:
      return 1.0, "Correct."
  if target_val and r == target_val:
    return 1.0, "Correct."
  return 0.0, "That is not the correct option."


def _grade_tf(question: dict, response: str) -> tuple[float, str]:
  expected = bool((question.get("answer_key") or {}).get("value", False))
  r = normalize(response).split()
  got = None
  for tok in r:
    if tok in _TRUE:
      got = True
      break
    if tok in _FALSE:
      got = False
      break
  if got is None:
    return 0.0, "Answer True or False."
  return (1.0, "Correct.") if got == expected else (0.0, "Incorrect.")


def _grade_fill(question: dict, response: str) -> tuple[float, str]:
  accepted = (question.get("answer_key") or {}).get("answers", []) or []
  r = normalize(response)
  for cand in accepted:
    if not cand:
      continue
    if (r and r == normalize(cand)) or normalize_ws(response) == normalize_ws(cand):
      return 1.0, "Correct."
  return 0.0, "Not quite — check spelling and terminology."


def _grade_command(question: dict, response: str) -> tuple[float, str]:
  key = question.get("answer_key") or {}
  accepted = key.get("commands", []) or []
  required = [normalize_ws(c) for c in accepted]
  r = normalize_ws(response).strip("`'\" ")
  if not r:
    return 0.0, "No command given."
  if r in required:
    return 1.0, "Correct."
  if r.lower() in [c.lower() for c in required]:
    return 0.75, "Almost — check exact casing of flags/arguments."
  tokens = key.get("tokens", []) or []
  if tokens:
    hit = sum(1 for t in tokens if normalize(t) in normalize(r))
    frac = hit / len(tokens)
    if frac >= 1:
      return 0.75, "Right idea, but not the exact command."
    if frac > 0:
      return round(frac * 0.5, 2), "Partially right — compare each flag and argument."
  return 0.0, "That command would not do the job."


def _grade_match(question: dict, response: str) -> tuple[float, str]:
  """Match left items to right ones. Response: '0:1,1:0,2:3' (left:right)."""
  key = question.get("answer_key") or {}
  options = question.get("options") or {}
  left = options.get("left", []) if isinstance(options, dict) else []
  try:
    pairs = {str(k): int(v) for k, v in (key.get("pairs") or {}).items()}
  except (ValueError, TypeError, AttributeError):
    return 0.0, "This question has no pairs to match."
  n = len(pairs) or len(left)
  if n == 0:
    return 0.0, "This question has no pairs to match."
  given: dict[str, int] = {}
  for chunk in str(response or "").split(","):
    if ":" not in chunk:
      continue
    a, b = chunk.split(":", 1)
    a, b = a.strip(), b.strip()
    if a.isdigit() and b.lstrip("-").isdigit():
      given[a] = int(b)
  if not given:
    return 0.0, "No matches given — pair each left item with a right one."
  hit = sum(1 for k, v in pairs.items() if given.get(k) == v)
  if hit == n:
    return 1.0, "Perfect — every pair matched."
  return round(hit / n, 2), f"{hit}/{n} pairs matched — review the misses below."


def _grade_order(question: dict, response: str) -> tuple[float, str]:
  """Order steps correctly. Response: option indices in claimed order."""
  key = question.get("answer_key") or {}
  try:
    want = [int(x) for x in (key.get("order") or [])]
  except (ValueError, TypeError):
    return 0.0, "This question has no steps to order."
  options = question.get("options") or []
  n = len(want)
  if n == 0:
    return 0.0, "This question has no steps to order."
  try:
    got = [int(x.strip()) for x in str(response or "").split(",") if x.strip()]
  except ValueError:
    return 0.0, "Answer with the step numbers in order, comma-separated."
  if sorted(got) != sorted(want) or len(got) != n or any(
      g < 0 or g >= len(options) for g in got):
    return 0.0, "Use every step exactly once, in your best order."
  if got == want:
    return 1.0, "Perfect sequence."
  pos = sum(1 for g, w in zip(got, want) if g == w)
  return round(pos / n, 2), f"{pos}/{n} steps in the right position."


def _grade_rubric(question: dict, response: str) -> tuple[float, dict, str]:
  rubric = question.get("rubric") or []
  r = normalize(response)
  if not r:
    return 0.0, {}, "No answer given."
  total = sum(float(item.get("weight", 1)) for item in rubric) or 1.0
  earned, scores, covered, missing = 0.0, {}, [], []
  for i, item in enumerate(rubric):
    label = item.get("label", f"point-{i + 1}")
    weight = float(item.get("weight", 1))
    concepts = [normalize(c) for c in (item.get("concepts", []) or []) if normalize(c)]
    toks = set(r.split())
    hit = any((c in r) if len(c) >= 3 else (c in toks) for c in concepts)
    scores[label] = round(weight if hit else 0.0, 2)
    if hit:
      earned += weight
      covered.append(label)
    else:
      missing.append(label)
  ratio = round(earned / total, 3)
  if ratio >= 0.99:
    fb = "Excellent — complete answer."
  elif ratio >= 0.7:
    fb = f"Good — covered: {', '.join(covered)}. Missing: {', '.join(missing)}."
  elif ratio > 0:
    fb = f"Partially correct — covered: {', '.join(covered)}. Missing: {', '.join(missing)}."
  else:
    fb = f"Not quite — a strong answer covers: {', '.join(missing)}."
  return ratio, {"earned": round(earned, 2), "total": round(total, 2), "items": scores}, fb


def grade(question: dict, response: str) -> dict:
  """Return {points, max_points, correct, feedback, rubric_scores}."""
  qtype = question.get("qtype", "short")
  if qtype in {"mcq", "decision"}:
    pts, fb = _grade_mcq(question, response)
    return {"points": pts, "max_points": 1.0, "correct": pts >= 1.0, "feedback": fb,
            "rubric_scores": None}
  if qtype == "tf":
    pts, fb = _grade_tf(question, response)
    return {"points": pts, "max_points": 1.0, "correct": pts >= 1.0, "feedback": fb,
            "rubric_scores": None}
  if qtype == "fill":
    pts, fb = _grade_fill(question, response)
    return {"points": pts, "max_points": 1.0, "correct": pts >= 1.0, "feedback": fb,
            "rubric_scores": None}
  if qtype == "command":
    pts, fb = _grade_command(question, response)
    return {"points": pts, "max_points": 1.0, "correct": pts >= 0.99, "feedback": fb,
            "rubric_scores": None}
  if qtype == "match":
    pts, fb = _grade_match(question, response)
    return {"points": pts, "max_points": 1.0, "correct": pts >= 1.0, "feedback": fb,
            "rubric_scores": None}
  if qtype == "order":
    pts, fb = _grade_order(question, response)
    return {"points": pts, "max_points": 1.0, "correct": pts >= 1.0, "feedback": fb,
            "rubric_scores": None}
  pts, scores, fb = _grade_rubric(question, response)
  return {"points": pts, "max_points": 1.0, "correct": pts >= 0.7, "feedback": fb,
          "rubric_scores": scores}


def correct_answer_text(question: dict) -> str:
  qtype = question.get("qtype", "short")
  key = question.get("answer_key") or {}
  if qtype in {"mcq", "decision"}:
    options = question.get("options") or []
    idx = key.get("index")
    if isinstance(idx, int) and 0 <= idx < len(options):
      return options[idx]
    return str(key.get("value", ""))
  if qtype == "tf":
    return "True" if key.get("value") else "False"
  if qtype == "fill":
    return (key.get("answers") or [""])[0]
  if qtype == "command":
    return (key.get("commands") or [""])[0]
  if qtype == "match":
    options = question.get("options") or {}
    left = options.get("left", []) if isinstance(options, dict) else []
    right = options.get("right", []) if isinstance(options, dict) else []
    try:
      pairs = {int(k): int(v) for k, v in (key.get("pairs") or {}).items()}
    except (ValueError, TypeError, AttributeError):
      return ""
    bits = []
    for li in sorted(pairs):
      if 0 <= li < len(left) and 0 <= pairs[li] < len(right):
        bits.append(f"{left[li]} → {right[pairs[li]]}")
    return "; ".join(bits)
  if qtype == "order":
    options = question.get("options") or []
    try:
      order = [int(x) for x in (key.get("order") or [])]
    except (ValueError, TypeError):
      return ""
    steps = [options[i] for i in order if 0 <= i < len(options)]
    return " → ".join(steps)
  return str(key.get("summary", "") or question.get("explanation", ""))
