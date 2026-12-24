import re
from datetime import datetime, timedelta

import pytest

from app.core.email_sender import fake_outbox
from app.core.models import AuthToken, User
from tests.test_auth import REGISTER, _bearer, _login, _register

API = "/api/v1/auth"


def _token_from(message) -> str:
    match = re.search(r"token=([A-Za-z0-9_\-]+)", message.body)
    assert match, message.body
    return match.group(1)


def _last_mail(to="ana@example.com", containing=""):
    mails = [m for m in fake_outbox() if m.to == to and containing in m.subject]
    assert mails, f"no e-mail to {to}"
    return mails[-1]


def _me(client, token):
    return client.get(f"{API}/me", headers=_bearer(token)).json()


# ---- verification -------------------------------------------------------------------------------------------

def test_registration_sends_a_verification_link_and_the_account_starts_unverified(client):
    _register(client)
    mail = _last_mail()
    assert "/pt-BR/verify-email?token=" in mail.body  # link in the learner's language
    assert _me(client, _login(client).json()["access_token"])["email_verified"] is False


def test_the_verification_link_verifies_the_address_once(client):
    _register(client)
    token = _token_from(_last_mail())
    session = _login(client).json()["access_token"]
    assert client.post(f"{API}/verify-email", json={"token": token}).status_code == 204
    assert _me(client, session)["email_verified"] is True
    assert client.post(f"{API}/verify-email", json={"token": token}).status_code == 400  # single use


def test_verification_rejects_unknown_expired_and_foreign_purpose_tokens(client, db_session):
    _register(client)
    assert client.post(f"{API}/verify-email", json={"token": "x" * 43}).json()["detail"] == {"code": "invalid_token"}
    token = _token_from(_last_mail())
    db_session.query(AuthToken).update({AuthToken.expires_at: datetime.utcnow() - timedelta(seconds=1)})
    db_session.commit()
    assert client.post(f"{API}/verify-email", json={"token": token}).status_code == 400
    # a password-reset token cannot verify an address
    client.post(f"{API}/forgot-password", json={"email": "ana@example.com"})
    reset_token = _token_from(_last_mail(containing="Redefina"))
    assert client.post(f"{API}/verify-email", json={"token": reset_token}).status_code == 400


def test_resend_verification_replaces_the_old_link_and_is_rate_limited(client):
    _register(client)
    first = _token_from(_last_mail())
    session = _bearer(_login(client).json()["access_token"])
    assert client.post(f"{API}/resend-verification", headers=session).status_code == 202
    second = _token_from(_last_mail())
    assert second != first
    assert client.post(f"{API}/verify-email", json={"token": first}).status_code == 400
    assert client.post(f"{API}/verify-email", json={"token": second}).status_code == 204
    assert client.post(f"{API}/resend-verification", headers=session).status_code == 202  # already verified: no-op
    assert len([m for m in fake_outbox() if "Confirme" in m.subject]) == 2


def test_resend_verification_requires_a_session_and_has_a_limit(client):
    assert client.post(f"{API}/resend-verification").status_code == 401
    _register(client)
    session = _bearer(_login(client).json()["access_token"])
    statuses = [client.post(f"{API}/resend-verification", headers=session).status_code for _ in range(4)]
    assert statuses == [202, 202, 202, 429]


# ---- password reset -----------------------------------------------------------------------------------------

def test_forgot_password_answers_the_same_for_known_and_unknown_addresses(client):
    _register(client)
    known = client.post(f"{API}/forgot-password", json={"email": "ana@example.com"})
    unknown = client.post(f"{API}/forgot-password", json={"email": "nobody@example.com"})
    assert (known.status_code, known.json()) == (unknown.status_code, unknown.json()) == (202, {"status": "accepted"})
    assert [m.to for m in fake_outbox() if "Redefina" in m.subject] == ["ana@example.com"]


def test_a_reset_link_sets_a_new_password_once_and_ends_every_session(client):
    _register(client)
    old_session = _login(client).json()["access_token"]
    client.post(f"{API}/forgot-password", json={"email": "Ana@Example.com"})
    token = _token_from(_last_mail(containing="Redefina"))
    r = client.post(f"{API}/reset-password", json={"token": token, "new_password": "a-brand-new-pass"})
    assert r.status_code == 204
    assert client.get(f"{API}/me", headers=_bearer(old_session)).status_code == 401  # sessions revoked
    assert _login(client, password="s3cret-pass").status_code == 401
    assert _login(client, password="a-brand-new-pass").status_code == 200
    assert client.post(f"{API}/reset-password", json={"token": token, "new_password": "another-pass-1"}).status_code == 400


def test_a_reset_also_proves_the_address_and_clears_a_login_lockout(client):
    _register(client)
    for _ in range(5):
        _login(client, password="wrong-password")
    assert _login(client).status_code == 429
    client.post(f"{API}/forgot-password", json={"email": "ana@example.com"})
    token = _token_from(_last_mail(containing="Redefina"))
    client.post(f"{API}/reset-password", json={"token": token, "new_password": "a-brand-new-pass"})
    session = _login(client, password="a-brand-new-pass")
    assert session.status_code == 200
    assert _me(client, session.json()["access_token"])["email_verified"] is True


def test_a_new_reset_request_invalidates_the_previous_link(client):
    _register(client)
    client.post(f"{API}/forgot-password", json={"email": "ana@example.com"})
    first = _token_from(_last_mail(containing="Redefina"))
    client.post(f"{API}/forgot-password", json={"email": "ana@example.com"})
    second = _token_from(_last_mail(containing="Redefina"))
    assert client.post(f"{API}/reset-password", json={"token": first, "new_password": "a-brand-new-pass"}).status_code == 400
    assert client.post(f"{API}/reset-password", json={"token": second, "new_password": "a-brand-new-pass"}).status_code == 204


def test_reset_rejects_bad_tokens_weak_passwords_and_inactive_users(client, db_session):
    _register(client)
    assert client.post(f"{API}/reset-password", json={"token": "y" * 43, "new_password": "a-brand-new-pass"}).status_code == 400
    client.post(f"{API}/forgot-password", json={"email": "ana@example.com"})
    token = _token_from(_last_mail(containing="Redefina"))
    assert client.post(f"{API}/reset-password", json={"token": token, "new_password": "short"}).status_code == 422
    db_session.query(User).update({User.is_active: False})
    db_session.commit()
    assert client.post(f"{API}/reset-password", json={"token": token, "new_password": "a-brand-new-pass"}).status_code == 400


def test_tokens_are_stored_hashed_never_raw(client, db_session):
    _register(client)
    token = _token_from(_last_mail())
    assert all(token not in row.token_hash and len(row.token_hash) == 64 for row in db_session.query(AuthToken))


def test_forgot_password_is_rate_limited_per_address_and_per_visitor(client):
    _register(client)
    for _ in range(5):
        client.post(f"{API}/forgot-password", json={"email": "ana@example.com"})
    assert len([m for m in fake_outbox() if "Redefina" in m.subject]) == 3  # per-address cap, answered the same
    statuses = [client.post(f"{API}/forgot-password", json={"email": f"u{i}@example.com"}).status_code for i in range(8)]
    assert statuses[-1] == 429 and statuses[0] == 202  # the per-visitor cap kicks in at 10 requests


def test_token_endpoints_are_rate_limited_per_visitor(client):
    codes = {client.post(f"{API}/verify-email", json={"token": "z" * 43}).status_code for _ in range(32)}
    assert codes == {400, 429}


# ---- notice to the owner of an existing address --------------------------------------------------------------

def test_signing_up_with_an_existing_address_notifies_its_owner_once(client):
    _register(client)
    _register(client, username="other")
    _register(client, username="third")
    notices = [m for m in fake_outbox() if "tentou" in m.subject]
    assert [m.to for m in notices] == ["ana@example.com"]
    assert "/pt-BR/forgot-password" in notices[0].body and "token=" not in notices[0].body


def test_a_failed_delivery_does_not_change_the_answer(client, monkeypatch):
    class Broken:
        def send(self, message):
            raise RuntimeError("smtp down")

    monkeypatch.setattr("app.core.email_sender.get_sender", lambda: Broken())
    assert _register(client).status_code == 202
    assert client.post(f"{API}/forgot-password", json={"email": "ana@example.com"}).status_code == 202


def test_email_language_follows_the_profile(client):
    client.post(f"{API}/register", json={**REGISTER, "email": "bob@example.com", "username": "bob", "language": "en"})
    mail = _last_mail(to="bob@example.com")
    assert mail.subject.startswith("Confirm") and "/en/verify-email?token=" in mail.body
