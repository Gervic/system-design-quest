from app.core.security import create_access_token

REGISTER = {
    "email": "Ana@Example.com",
    "password": "s3cret-pass",
    "username": "ana",
    "language": "pt-BR",
}


def _register(client, **overrides):
    return client.post("/api/v1/auth/register", json={**REGISTER, **overrides})


def _login(client, password="s3cret-pass", email="ana@example.com"):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def test_register_creates_user_and_profile(client):
    r = _register(client)
    assert r.status_code == 202
    assert r.json() == {"status": "accepted"}  # nothing about the account is returned
    token = _login(client).json()["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}).json()
    assert me["email"] == "ana@example.com"
    assert me["profile"]["language"] == "pt-BR"
    assert me["profile"]["current_career_level"] == "tech_explorer"
    assert "password" not in me and "password_hash" not in me


def test_register_does_not_reveal_whether_an_email_is_registered(client, db_session):
    from app.core.models import User

    new = _register(client)
    existing = _register(client, username="other")  # same e-mail, different username
    assert (new.status_code, new.json()) == (existing.status_code, existing.json()) == (202, {"status": "accepted"})
    assert db_session.query(User).count() == 1
    # The existing account is untouched: the original password still works, the "new" one does not.
    assert _login(client).status_code == 200
    assert _login(client, password="another-pass1").status_code == 401


def test_register_existing_email_with_a_taken_username_is_still_indistinguishable(client):
    _register(client)
    r = _register(client, username="ana")  # e-mail and username both taken
    assert (r.status_code, r.json()) == (202, {"status": "accepted"})


def test_register_taken_username_with_a_new_email_is_a_conflict(client):
    assert _register(client).status_code == 202
    r = _register(client, email="b@example.com")
    assert r.status_code == 409 and "username" in r.json()["detail"].lower()


def test_register_validation(client):
    assert _register(client, password="short").status_code == 422
    assert _register(client, language="fr").status_code == 422
    assert _register(client, email="not-an-email").status_code == 422
    assert _register(client, username="bad name!").status_code == 422


def test_login_and_me(client):
    _register(client)
    r = _login(client)
    assert r.status_code == 200
    token = r.json()["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["profile"]["username"] == "ana"


def test_login_wrong_password_or_unknown_user(client):
    _register(client)
    assert _login(client, password="wrong-password").status_code == 401
    assert _login(client, email="nobody@example.com").status_code == 401


def test_me_requires_valid_token(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    bad = {"Authorization": "Bearer garbage"}
    assert client.get("/api/v1/auth/me", headers=bad).status_code == 401
    expired = create_access_token("x", expires_minutes=-1)
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


def test_me_rejects_inactive_user(client, db_session):
    from app.core.models import User

    _register(client)
    token = _login(client).json()["access_token"]
    user = db_session.query(User).one()
    user.is_active = False
    db_session.commit()
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_me_reports_the_admin_role_as_a_display_hint(client, db_session):
    from app.core.models import User
    from tests.conftest import make_user

    headers = make_user(client, "ana")
    assert client.get("/api/v1/auth/me", headers=headers).json()["is_admin"] is False
    db_session.query(User).filter_by(email="ana@example.com").update({"is_admin": True})
    db_session.commit()
    assert client.get("/api/v1/auth/me", headers=headers).json()["is_admin"] is True


def _bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_logout_revokes_the_token_immediately(client):
    _register(client)
    token = _login(client).json()["access_token"]
    assert client.get("/api/v1/auth/me", headers=_bearer(token)).status_code == 200
    assert client.post("/api/v1/auth/logout", headers=_bearer(token)).status_code == 204
    assert client.get("/api/v1/auth/me", headers=_bearer(token)).status_code == 401
    assert client.post("/api/v1/auth/logout", headers=_bearer(token)).status_code == 401  # not repeatable


def test_logout_signs_out_every_session_and_a_new_login_works(client):
    _register(client)
    first, second = (_login(client).json()["access_token"] for _ in range(2))
    client.post("/api/v1/auth/logout", headers=_bearer(first))
    assert client.get("/api/v1/auth/me", headers=_bearer(second)).status_code == 401
    fresh = _login(client).json()["access_token"]
    assert client.get("/api/v1/auth/me", headers=_bearer(fresh)).status_code == 200


def test_logout_only_affects_the_caller(client):
    from tests.conftest import make_user

    ana, bob = make_user(client, "ana"), make_user(client, "bob")
    assert client.post("/api/v1/auth/logout", headers=ana).status_code == 204
    assert client.get("/api/v1/auth/me", headers=ana).status_code == 401
    assert client.get("/api/v1/auth/me", headers=bob).status_code == 200


def test_logout_requires_a_valid_token(client):
    assert client.post("/api/v1/auth/logout").status_code == 401
    assert client.post("/api/v1/auth/logout", headers=_bearer("garbage")).status_code == 401


def test_a_token_without_a_version_claim_counts_as_version_zero(client):
    from jose import jwt

    from app.core.config import settings
    from datetime import datetime, timedelta, timezone

    _register(client)
    user_id = client.get("/api/v1/auth/me", headers=_bearer(_login(client).json()["access_token"])).json()["id"]
    legacy = jwt.encode({"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.SECRET_KEY, algorithm="HS256")
    assert client.get("/api/v1/auth/me", headers=_bearer(legacy)).status_code == 200


# ---- session renewal -------------------------------------------------------------------------------------------

def _claims(token):
    from jose import jwt

    from app.core.config import settings

    return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])


def test_refresh_issues_a_new_token_that_keeps_the_login_time_and_version(client):
    _register(client)
    first = _login(client).json()["access_token"]
    r = client.post("/api/v1/auth/refresh", headers=_bearer(first))
    assert r.status_code == 200
    second = r.json()["access_token"]
    assert client.get("/api/v1/auth/me", headers=_bearer(second)).status_code == 200
    a, b = _claims(first), _claims(second)
    assert (b["sub"], b["tv"], b["at"]) == (a["sub"], a["tv"], a["at"])
    assert b["exp"] >= a["exp"]


def test_refresh_requires_a_valid_token(client):
    from app.core.security import create_access_token

    assert client.post("/api/v1/auth/refresh").status_code == 401
    assert client.post("/api/v1/auth/refresh", headers=_bearer("garbage")).status_code == 401
    _register(client)
    expired = create_access_token(client.get("/api/v1/auth/me", headers=_bearer(_login(client).json()["access_token"])).json()["id"], expires_minutes=-1)
    assert client.post("/api/v1/auth/refresh", headers=_bearer(expired)).status_code == 401


def test_a_revoked_session_cannot_be_renewed_and_a_renewed_one_is_revoked_by_logout(client):
    _register(client)
    first = _login(client).json()["access_token"]
    renewed = client.post("/api/v1/auth/refresh", headers=_bearer(first)).json()["access_token"]
    assert client.post("/api/v1/auth/logout", headers=_bearer(renewed)).status_code == 204
    assert client.get("/api/v1/auth/me", headers=_bearer(renewed)).status_code == 401
    assert client.post("/api/v1/auth/refresh", headers=_bearer(first)).status_code == 401  # same version, now revoked


def test_a_session_cannot_be_renewed_past_the_absolute_limit(client):
    from datetime import datetime, timedelta, timezone

    from app.core.config import settings
    from app.core.security import create_access_token

    _register(client)
    user_id = client.get("/api/v1/auth/me", headers=_bearer(_login(client).json()["access_token"])).json()["id"]
    long_ago = int((datetime.now(timezone.utc) - timedelta(hours=settings.SESSION_MAX_AGE_HOURS, minutes=1)).timestamp())
    old_session = create_access_token(user_id, auth_time=long_ago)
    assert client.get("/api/v1/auth/me", headers=_bearer(old_session)).status_code == 200  # still valid on its own
    r = client.post("/api/v1/auth/refresh", headers=_bearer(old_session))
    assert r.status_code == 401 and r.json()["detail"] == {"code": "session_expired"}
    recent = create_access_token(user_id, auth_time=long_ago + 3600 * 24)
    assert client.post("/api/v1/auth/refresh", headers=_bearer(recent)).status_code == 200


def test_a_token_without_a_login_time_can_be_renewed_and_gets_one(client):
    from datetime import datetime, timedelta, timezone

    from jose import jwt

    from app.core.config import settings

    _register(client)
    user_id = client.get("/api/v1/auth/me", headers=_bearer(_login(client).json()["access_token"])).json()["id"]
    legacy = jwt.encode({"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(minutes=5)}, settings.SECRET_KEY, algorithm="HS256")
    renewed = client.post("/api/v1/auth/refresh", headers=_bearer(legacy)).json()["access_token"]
    assert isinstance(_claims(renewed)["at"], int)


def test_refresh_is_rate_limited_per_user(client, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "AUTH_REFRESH_MAX_PER_USER", 3)
    _register(client)
    token = _login(client).json()["access_token"]
    statuses = [client.post("/api/v1/auth/refresh", headers=_bearer(token)).status_code for _ in range(4)]
    assert statuses == [200, 200, 200, 429]
