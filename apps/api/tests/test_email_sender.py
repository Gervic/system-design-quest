import json

import pytest

from app.core import email_sender
from app.core.config import settings
from app.core.email_sender import Email, FileEmailSender, SmtpEmailSender, get_sender

MAIL = Email(to="ana@example.com", subject="Hello", body="Body with https://x.example/?token=abc")


def test_get_sender_follows_the_configured_provider(monkeypatch):
    for provider, cls in (("file", FileEmailSender), ("smtp", SmtpEmailSender), ("console", email_sender.ConsoleEmailSender)):
        monkeypatch.setattr(settings, "EMAIL_PROVIDER", provider)
        assert isinstance(get_sender(), cls)
    monkeypatch.setattr(settings, "EMAIL_PROVIDER", "fake")
    assert get_sender() is email_sender._fake


def test_file_sender_writes_one_json_message_per_mail(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "EMAIL_OUTBOX_DIR", str(tmp_path / "outbox"))
    FileEmailSender().send(MAIL)
    FileEmailSender().send(Email(to="b@example.com", subject="Second", body="x"))
    files = sorted((tmp_path / "outbox").glob("*.json"))
    assert [json.loads(f.read_text())["subject"] for f in files] == ["Hello", "Second"]


def test_smtp_sender_uses_starttls_login_and_the_configured_sender(monkeypatch):
    calls = []

    class FakeSMTP:
        def __init__(self, host, port, timeout):
            calls.append(("connect", host, port))

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def starttls(self, context):
            calls.append(("starttls",))

        def login(self, user, password):
            calls.append(("login", user))

        def send_message(self, mail):
            calls.append(("send", mail["From"], mail["To"], mail["Subject"]))

    monkeypatch.setattr(email_sender.smtplib, "SMTP", FakeSMTP)
    for name, value in (("SMTP_HOST", "smtp.example.com"), ("SMTP_PORT", 587), ("SMTP_USERNAME", "u"), ("SMTP_PASSWORD", "p"), ("SMTP_STARTTLS", True)):
        monkeypatch.setattr(settings, name, value)
    SmtpEmailSender().send(MAIL)
    assert calls == [
        ("connect", "smtp.example.com", 587), ("starttls",), ("login", "u"),
        ("send", settings.EMAIL_FROM, "ana@example.com", "Hello"),
    ]


def test_smtp_sender_needs_a_host(monkeypatch):
    monkeypatch.setattr(settings, "SMTP_HOST", "")
    with pytest.raises(RuntimeError):
        SmtpEmailSender().send(MAIL)


def test_failures_are_logged_without_the_body(monkeypatch, caplog):
    class Broken:
        def send(self, message):
            raise RuntimeError("boom")

    monkeypatch.setattr(email_sender, "get_sender", lambda: Broken())
    email_sender.send_email_safely(MAIL)
    assert "token=abc" not in caplog.text and "ana@" not in caplog.text and "example.com" in caplog.text
