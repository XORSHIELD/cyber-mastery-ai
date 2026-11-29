"""Verification email delivery: SMTP when configured, console in dev."""
from __future__ import annotations

import smtplib
from email.message import EmailMessage

from ..config import get_settings


class MailError(Exception):
  pass


def send_code(to_email: str, code: str) -> str:
  """Send a verification code. Returns "smtp" or "console"."""
  settings = get_settings()
  if not (settings.SMTP_HOST and settings.SMTP_USER):
    print(f"[xorshield] verification code for {to_email}: {code}", flush=True)
    return "console"
  msg = EmailMessage()
  msg["Subject"] = "Your XORSHIELD verification code"
  msg["From"] = settings.SMTP_FROM
  msg["To"] = to_email
  msg.set_content(
    f"Your XORSHIELD verification code is: {code}\n\n"
    f"It expires in {settings.VERIFY_TTL_MINUTES} minutes. "
    "If you did not request this, ignore this email."
  )
  try:
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as smtp:
      smtp.starttls()
      smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
      smtp.send_message(msg)
  except (smtplib.SMTPException, OSError) as exc:
    raise MailError(f"could not send verification email: {exc}") from exc
  return "smtp"
