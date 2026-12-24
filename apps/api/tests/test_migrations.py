from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.core.models import Base

API_DIR = Path(__file__).resolve().parents[1]


def _config(url: str, monkeypatch) -> Config:
    monkeypatch.setattr("app.core.config.settings.DATABASE_URL", url)
    cfg = Config(str(API_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(API_DIR / "alembic"))
    return cfg


def test_upgrade_creates_all_model_tables_and_downgrades(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'm.db'}"
    cfg = _config(url, monkeypatch)
    command.upgrade(cfg, "head")
    tables = set(inspect(create_engine(url)).get_table_names())
    assert set(Base.metadata.tables) <= tables
    command.downgrade(cfg, "base")
    assert set(Base.metadata.tables).isdisjoint(inspect(create_engine(url)).get_table_names())


def test_models_match_migrations(tmp_path, monkeypatch):
    """Fails if a model changes without a new migration."""
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    url = f"sqlite:///{tmp_path / 'd.db'}"
    command.upgrade(_config(url, monkeypatch), "head")
    with create_engine(url).connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert diff == []
