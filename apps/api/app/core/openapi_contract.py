"""The published OpenAPI document (packages/contracts/openapi.json), built from the FastAPI app.

The frontend generates its API response/request types from it (`npm run generate:types` in apps/web), so a
change to a Pydantic response model reaches TypeScript through this file. A test fails when it is stale."""
import json
from pathlib import Path

OPENAPI_PATH = Path(__file__).resolve().parents[4] / "packages" / "contracts" / "openapi.json"


def build_openapi() -> dict:
    from app.main import app

    return app.openapi()


def dump(document: dict) -> str:
    return json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
