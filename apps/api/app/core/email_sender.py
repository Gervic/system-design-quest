"""Outgoing account e-mails behind a small adapter (CLAUDE.md 2.12: external services stay swappable).

Providers (settings.EMAIL_PROVIDER): "smtp" sends through an SMTP server; "console" logs the message (development);
"file" writes it as JSON under EMAIL_OUTBOX_DIR (end-to-end tests); "fake" keeps it in memory (unit tests).
Everything except "smtp" leaves tokens readable and is refused in production (see config.py).
"""
import json
import logging
import smtplib
import ssl
import time
import uuid
from dataclasses import asdict, dataclass
from email.message import EmailMessage
from pathlib import Path
from typing import List

from app.core.config import settings

log = logging.getLogger("app.email")


@dataclass(frozen=True)
class Email:
    to: str
    subject: str
    body: str


class FakeEmailSender:
    def __init__(self) -> None:
        self.outbox: List[Email] = []

    def send(self, message: Email) -> None:
        self.outbox.append(message)


class ConsoleEmailSender:
    def send(self, message: Email) -> None:
        log.info("E-mail to %s | %s\n%s", message.to, message.subject, message.body)


class FileEmailSender:
    def send(self, message: Email) -> None:
        directory = Path(settings.EMAIL_OUTBOX_DIR)
        directory.mkdir(parents=True, exist_ok=True)
        # Sortable name: the newest message for an address is the last one.
        path = directory / f"{time.time_ns()}-{uuid.uuid4().hex[:8]}.json"
        path.write_text(json.dumps(asdict(message)), encoding="utf-8")


class SmtpEmailSender:
    def send(self, message: Email) -> None:
        if not settings.SMTP_HOST:
            raise RuntimeError("SMTP_HOST is not configured")
        mail = EmailMessage()
        mail["From"], mail["To"], mail["Subject"] = settings.EMAIL_FROM, message.to, message.subject
        mail.set_content(message.body)
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as smtp:
            if settings.SMTP_STARTTLS:
                smtp.starttls(context=ssl.create_default_context())
            if settings.SMTP_USERNAME:
                smtp.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            smtp.send_message(mail)


_fake = FakeEmailSender()


def fake_outbox() -> List[Email]:
    return _fake.outbox


def get_sender():
    provider = settings.EMAIL_PROVIDER
    if provider == "smtp":
        return SmtpEmailSender()
    if provider == "file":
        return FileEmailSender()
    if provider == "fake":
        return _fake
    return ConsoleEmailSender()


def send_email_safely(message: Email) -> None:
    """Used from background tasks: a delivery failure must never change the HTTP answer (that would leak
    whether an address exists), so it is logged without the body (which holds a token) and swallowed."""
    try:
        get_sender().send(message)
    except Exception:  # noqa: BLE001 - deliberately broad, see above
        log.exception("Could not send an account e-mail (recipient domain: %s)", message.to.rpartition("@")[2])
