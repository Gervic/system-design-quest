import os

os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.models import Base
from app.database.session import get_db
from app.main import app


@pytest.fixture(autouse=True)
def _fresh_rate_limits():
    """The limiter is process-wide state: every test starts with empty windows."""
    from app.core.rate_limit import limiter

    limiter.reset()
    yield
    limiter.reset()


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session):
    def _override():
        yield db_session

    app.dependency_overrides[get_db] = _override
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture()
def seeded(db_session, monkeypatch):
    """Base data and the seeded lessons, created through the real seeding code."""
    from app.core import init_db

    monkeypatch.setattr(init_db, "SessionLocal", lambda: db_session)
    monkeypatch.setattr(init_db, "run_migrations", lambda: None)  # tables already created
    monkeypatch.setattr(db_session, "close", lambda: None)
    init_db.init_database()
    return db_session


def make_user(client, name="ana", language="en"):
    """Register a user and return its Authorization headers."""
    body = {"email": f"{name}@example.com", "password": "s3cret-pass", "username": name, "language": language}
    assert client.post("/api/v1/auth/register", json=body).status_code == 201
    token = client.post("/api/v1/auth/login", json={"email": body["email"], "password": body["password"]}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
