"""Verification email delivery: SMTP when configured, console in dev."""
from __future__ import annotations

import smtplib
from email.message import EmailMessage

from ..config import get_settings


class MailError(Exception):
  pass


def is_email_configured() -> bool:
  """True when SMTP delivery is configured (host + credentials present)."""
  settings = get_settings()
  return bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)


def _print_console_code(to_email: str, code: str) -> None:
  print(f"[xorshield] verification code for {to_email}: {code}", flush=True)


def send_code(to_email: str, code: str) -> str:
  """Send a verification code. Returns "smtp" or "console".

  Raises MailError when SMTP is configured but delivery fails, so callers
  can report the failure instead of silently pretending the email went out.
  """
  settings = get_settings()
  if not is_email_configured():
    _print_console_code(to_email, code)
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
    if settings.SMTP_PORT == 465:
      # Implicit TLS (e.g. Gmail SSL port).
      with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT,
                            timeout=15) as smtp:
        smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        smtp.send_message(msg)
    else:
      # STARTTLS (port 587) or plain local relay.
      with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT,
                        timeout=15) as smtp:
        try:
          smtp.starttls()
        except smtplib.SMTPException:
          # Local relays (MailHog/Mailpit) offer no STARTTLS; proceed plain.
          pass
        smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        smtp.send_message(msg)
  except smtplib.SMTPAuthenticationError as exc:
    raise MailError(
      "SMTP login rejected — check SMTP_USER / SMTP_PASSWORD "
      "(Gmail needs an App Password, not your normal password)."
    ) from exc
  except (smtplib.SMTPException, OSError) as exc:
    raise MailError(
      f"could not send verification email via {settings.SMTP_HOST}: "
      f"{settings.SMTP_PORT}: {exc}"
    ) from exc
  return "smtp"
