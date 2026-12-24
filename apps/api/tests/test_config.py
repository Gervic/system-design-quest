from pathlib import Path

from app.core.config import Settings

ENV_EXAMPLE = Path(__file__).resolve().parents[3] / ".env.example"


def test_env_example_loads_as_backend_settings():
    """The documented setup is `cp .env.example apps/api/.env`; it must not break the API."""
    loaded = Settings(_env_file=ENV_EXAMPLE)
    assert loaded.MENTOR_PROVIDER == "rule_based"
    assert loaded.API_V1_STR == "/api/v1"
