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
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "ana@example.com"
    assert body["profile"]["language"] == "pt-BR"
    assert body["profile"]["current_career_level"] == "tech_explorer"
    assert "password" not in body and "password_hash" not in body


def test_register_duplicate_email_and_username(client):
    assert _register(client).status_code == 201
    assert _register(client, username="other").status_code == 409
    assert _register(client, email="b@example.com").status_code == 409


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
