"""Regenerate packages/contracts/architecture.schema.json. Run from apps/api:
    python scripts/export_architecture_schema.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.modules.architecture.contract import SCHEMA_PATH, build_schema, dump  # noqa: E402

SCHEMA_PATH.write_text(dump(build_schema()), encoding="utf-8")
print(f"wrote {SCHEMA_PATH}")
