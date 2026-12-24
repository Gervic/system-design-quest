from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from app.core import init_db
from app.core.seed_content import LESSONS
from app.core.models import Achievement, Lesson, Mission, Quiz, Track


def test_init_database_migrates_and_seeds_idempotently(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'init.db'}"
    monkeypatch.setattr("app.core.config.settings.DATABASE_URL", url)
    engine = create_engine(url)
    monkeypatch.setattr(init_db, "SessionLocal", sessionmaker(bind=engine))

    init_db.init_database()
    init_db.init_database()  # second run must not duplicate seed data

    # Schema is managed by Alembic (version table present), not create_all.
    assert "alembic_version" in inspect(engine).get_table_names()
    with sessionmaker(bind=engine)() as db:
        assert db.query(Track).count() == 1
        assert db.query(Mission).count() == 5
        assert db.query(Achievement).count() == 6
        assert db.query(Lesson).count() == len(LESSONS)
        assert db.query(Quiz).count() == 2 * len(LESSONS)  # one per lesson and language
