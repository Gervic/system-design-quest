"""Regenerate packages/contracts/openapi.json. Run from apps/api:
    python scripts/export_openapi.py
Then run `npm run generate:types` in apps/web to refresh the TypeScript types.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.openapi_contract import OPENAPI_PATH, build_openapi, dump  # noqa: E402

OPENAPI_PATH.write_text(dump(build_openapi()), encoding="utf-8")
print(f"wrote {OPENAPI_PATH}")
