"""In-process API usage tracking for the admin panel.

Per-worker memory (accurate for the default single-worker deploy; aggregate
at the load balancer when scaling out). Bounded: at most 300 distinct paths
and the 100 most recent errors are kept.
"""
from __future__ import annotations

import time
from collections import Counter, deque

_started = time.time()
_counts: Counter = Counter()
_errors: deque = deque(maxlen=100)


def record(path: str, status: int) -> None:
  if len(_counts) < 300 or path in _counts:
    _counts[(path, status)] += 1
  if status >= 400:
    _errors.append({"path": path, "status": status, "at": int(time.time())})


def snapshot() -> dict:
  by_path: dict[str, dict] = {}
  for (path, status), n in _counts.items():
    entry = by_path.setdefault(path, {"total": 0, "errors": 0})
    entry["total"] += n
    if status >= 400:
      entry["errors"] += n
  top = sorted(by_path.items(), key=lambda kv: kv[1]["total"], reverse=True)[:50]
  return {"since_boot_seconds": int(time.time() - _started),
          "paths": [{"path": p, **v} for p, v in top],
          "recent_errors": list(reversed(_errors))[:20]}
