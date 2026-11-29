"""CLI entry so `python -m app.seed` works (see README quickstart)."""
from __future__ import annotations

from . import seed

if __name__ == "__main__":
  print(seed())
