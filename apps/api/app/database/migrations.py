from pathlib import Path

from alembic import command
from alembic.config import Config

API_DIR = Path(__file__).resolve().parents[2]


def run_migrations(revision: str = "head") -> None:
    """Apply Alembic migrations. The database URL comes from settings.DATABASE_URL (see alembic/env.py)."""
    cfg = Config(str(API_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(API_DIR / "alembic"))
    command.upgrade(cfg, revision)
