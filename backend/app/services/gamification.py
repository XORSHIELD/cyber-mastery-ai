"""Gamification: XP, streaks, badges. Pure rules; awarding needs a connection."""
from __future__ import annotations

from datetime import date

from .. import repositories as repo

BADGE_DEFS = [
  ("first-steps", "First Steps", "Complete your first quiz or exam.", 10),
  ("sharpshooter", "Sharpshooter", "Score 90%+ on any exam.", 25),
  ("week-warrior", "Week Warrior", "Learn 7 days in a row.", 50),
  ("centurion", "Centurion", "Answer 100 questions.", 40),
  ("marathoner", "Marathoner", "Answer 500 questions.", 100),
  ("deep-diver", "Deep Diver", "Reach 80% mastery in any topic.", 30),
  ("http-explorer", "HTTP Explorer", "Reach 60% mastery on DNS, DHCP and HTTP.", 20),
  ("dns-detective", "DNS Detective", "Answer 15 questions on DNS, DHCP and HTTP.", 15),
  ("tcp-specialist", "TCP Specialist", "Reach 60% mastery on TCP and UDP.", 20),
  ("udp-specialist", "UDP Specialist", "Answer 20 questions on TCP and UDP.", 25),
  ("port-scanner", "Port Scanner", "Answer 25 questions on ports and protocols.", 20),
  ("protocol-investigator", "Protocol Investigator", "Reach 60% mastery on ports and protocols.", 25),
  ("wireshark-analyst", "Wireshark Analyst", "Reach 60% mastery on packet analysis.", 20),
  ("packet-hunter", "Packet Hunter", "Reach 50% packet-analysis mastery with 10+ transport questions.", 30),
  ("firewall-defender", "Firewall Defender", "Reach 60% mastery on firewalls and network security.", 20),
  ("networking-master", "Networking Master", "Reach 85% academy mastery.", 100),
]


def xp_for_attempt(score_pct: float, mode: str, num_questions: int) -> int:
  base = max(1, round(score_pct / 10))
  bonus = {"exam": 5, "daily": 5, "weekly": 8, "interview": 4, "sim": 4,
           "track": 5, "memory": 5}.get(mode, 0)
  return base + bonus + min(num_questions, 10)


_LEVELS = [
  (0, "Novice"), (100, "Apprentice"), (300, "Practitioner"), (600, "Specialist"),
  (1000, "Expert"), (1500, "Master"), (2500, "Sage"), (4000, "Legend"),
]


def xp_level(total_xp: int) -> tuple[int, str]:
  """Earned rank from lifetime XP: (level number, title)."""
  level, title = 1, _LEVELS[0][1]
  for i, (need, name) in enumerate(_LEVELS, start=1):
    if total_xp >= need:
      level, title = i, name
  return level, title


def update_streak(user: dict, today: str | None = None) -> int:
  today = today or date.today().isoformat()
  last = user.get("streak_last_date", "") or ""
  if last == today:
    return int(user.get("streak_count", 0))
  if _is_yesterday(last, today):
    return int(user.get("streak_count", 0)) + 1
  return 1


def _is_yesterday(last: str, today: str) -> bool:
  try:
    y, m, d = (int(x) for x in last.split("-"))
    ty, tm, td = (int(x) for x in today.split("-"))
    from datetime import date as _d
    return (_d(ty, tm, td) - _d(y, m, d)).days == 1
  except (ValueError, TypeError):
    return False


def check_badges(conn, user: dict, totals: dict, progress_rows: list[dict],
                 last_exam_pct: float | None = None) -> list[str]:
  earned: list[str] = []
  user_id = user["id"]
  if totals.get("attempts", 0) >= 1:
    earned += _try(conn, user_id, "first-steps")
  if (last_exam_pct or 0) >= 90:
    earned += _try(conn, user_id, "sharpshooter")
  if int(user.get("streak_count", 0)) >= 7:
    earned += _try(conn, user_id, "week-warrior")
  if totals.get("questions", 0) >= 100:
    earned += _try(conn, user_id, "centurion")
  if totals.get("questions", 0) >= 500:
    earned += _try(conn, user_id, "marathoner")
  if any(r.get("mastery", 0) >= 80 for r in progress_rows):
    earned += _try(conn, user_id, "deep-diver")
  return earned


def _try(conn, user_id: int, slug: str) -> list[str]:
  badge = repo.award_badge(conn, user_id, slug)
  if badge:
    user = repo.get_user_by_id(conn, user_id)
    repo.update_user(conn, user_id, xp=int(user["xp"]) + int(badge["xp_reward"]))
    return [slug]
  return []
