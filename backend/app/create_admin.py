"""Create or promote the first admin.

Usage:  python -m app.create_admin --email you@example.com --password "..."

Prefer the interactive prompt (or ADMIN_PASSWORD env): CLI arguments are
visible to other processes on shared machines.
"""
from __future__ import annotations

import argparse
import getpass
import os

from . import repositories as repo
from .database import connect, init_db
from .security import hash_password


def main() -> None:
  parser = argparse.ArgumentParser()
  parser.add_argument("--email", default=os.getenv("ADMIN_EMAIL", ""))
  parser.add_argument("--password", default=os.getenv("ADMIN_PASSWORD", ""))
  args = parser.parse_args()
  email = args.email.strip().lower()
  password = args.password
  if not email:
    email = input("Admin email: ").strip().lower()
  if not password or password == "change-me-now":
    password = getpass.getpass("Admin password (min 8 chars): ")
  if "@" not in email or len(password) < 8:
    raise SystemExit("Need a valid email and a password of 8+ characters.")
  init_db()
  conn = connect()
  try:
    user = repo.get_user_by_email(conn, email)
    if user:
      repo.update_user(conn, user["id"], role="admin", password_hash=hash_password(password))
      print(f"Promoted {email} to admin.")
    else:
      repo.create_user(conn, email, hash_password(password), display_name="Admin",
                       level="advanced", role="admin")
      print(f"Created admin {email}.")
  finally:
    conn.close()


if __name__ == "__main__":
  main()
