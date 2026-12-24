import pytest

from app.core.config import settings
from app.core.rate_limit import SlidingWindowLimiter

REGISTER = {"email": "a@example.com", "username": "alice", "password": "correct-horse-battery"}


class FakeClock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def test_limiter_counts_within_window_and_forgets_after():
    clock = FakeClock()
    lim = SlidingWindowLimiter(clock)
    for _ in range(3):
        lim.hit("k", 60)
    assert lim.count("k", 60) == 3
    clock.now += 59
    assert lim.count("k", 60) == 3
    assert lim.retry_after("k", 60) == 2
    clock.now += 2
    assert lim.count("k", 60) == 0
    assert lim.count("other", 60) == 0


def test_limiter_reset_clears_one_key_or_all():
    lim = SlidingWindowLimiter(FakeClock())
    lim.hit("a", 60)
    lim.hit("b", 60)
    lim.reset("a")
    assert (lim.count("a", 60), lim.count("b", 60)) == (0, 1)
    lim.reset()
    assert lim.count("b", 60) == 0


def _login(client, email, password, **headers):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password}, headers=headers)


def test_login_blocks_after_repeated_failures_even_with_the_right_password(client, monkeypatch):
    client.post("/api/v1/auth/register", json=REGISTER)
    monkeypatch.setattr(settings, "AUTH_LOGIN_MAX_FAILURES_PER_EMAIL", 3)
    for _ in range(3):
        assert _login(client, "a@example.com", "wrong-password").status_code == 401
    blocked = _login(client, "a@example.com", "correct-horse-battery")
    assert blocked.status_code == 429
    assert blocked.json()["detail"] == {"code": "rate_limited"}
    assert int(blocked.headers["Retry-After"]) >= 1


def test_unknown_emails_are_limited_the_same_way(client, monkeypatch):
    """No difference between a real and a made-up account (no enumeration through the limit)."""
    monkeypatch.setattr(settings, "AUTH_LOGIN_MAX_FAILURES_PER_EMAIL", 2)
    for _ in range(2):
        assert _login(client, "ghost@example.com", "whatever-password").status_code == 401
    assert _login(client, "ghost@example.com", "whatever-password").status_code == 429


def test_successful_login_clears_the_failure_count(client, monkeypatch):
    client.post("/api/v1/auth/register", json=REGISTER)
    monkeypatch.setattr(settings, "AUTH_LOGIN_MAX_FAILURES_PER_EMAIL", 3)
    for _ in range(2):
        _login(client, "a@example.com", "wrong-password")
    assert _login(client, "a@example.com", "correct-horse-battery").status_code == 200
    for _ in range(2):
        assert _login(client, "a@example.com", "wrong-password").status_code == 401


def test_failures_for_one_email_do_not_block_another(client, monkeypatch):
    client.post("/api/v1/auth/register", json=REGISTER)
    client.post("/api/v1/auth/register", json={**REGISTER, "email": "b@example.com", "username": "bob"})
    monkeypatch.setattr(settings, "AUTH_LOGIN_MAX_FAILURES_PER_EMAIL", 2)
    for _ in range(2):
        _login(client, "a@example.com", "wrong-password")
    assert _login(client, "a@example.com", "correct-horse-battery").status_code == 429
    assert _login(client, "b@example.com", "correct-horse-battery").status_code == 200


def test_login_attempts_per_address_are_limited(client, monkeypatch):
    monkeypatch.setattr(settings, "AUTH_LOGIN_MAX_ATTEMPTS_PER_IP", 3)
    for i in range(3):
        assert _login(client, f"user{i}@example.com", "wrong-password").status_code == 401
    assert _login(client, "another@example.com", "wrong-password").status_code == 429


def test_register_is_limited_per_address(client, monkeypatch):
    monkeypatch.setattr(settings, "AUTH_REGISTER_MAX_PER_IP", 2)
    for i in range(2):
        r = client.post("/api/v1/auth/register", json={**REGISTER, "email": f"u{i}@example.com", "username": f"user{i}"})
        assert r.status_code == 201
    blocked = client.post("/api/v1/auth/register", json={**REGISTER, "email": "u9@example.com", "username": "user9"})
    assert blocked.status_code == 429


@pytest.mark.parametrize("trust,expect_blocked", [(False, True), (True, False)])
def test_forwarded_address_is_used_only_when_trusted(client, monkeypatch, trust, expect_blocked):
    monkeypatch.setattr(settings, "AUTH_TRUST_PROXY_HEADERS", trust)
    monkeypatch.setattr(settings, "AUTH_REGISTER_MAX_PER_IP", 1)
    first = client.post("/api/v1/auth/register", json=REGISTER, headers={"X-Forwarded-For": "203.0.113.1"})
    assert first.status_code == 201
    second = client.post(
        "/api/v1/auth/register",
        json={**REGISTER, "email": "b@example.com", "username": "bob"},
        headers={"X-Forwarded-For": "203.0.113.2"},
    )
    assert (second.status_code == 429) is expect_blocked
