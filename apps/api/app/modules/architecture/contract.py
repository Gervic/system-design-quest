"""Builds the published JSON Schema for the architecture document from the canonical models."""
import json
from pathlib import Path

from app.modules.architecture.catalog import COMPONENTS
from app.modules.architecture.graph import ArchitectureGraph

SCHEMA_PATH = Path(__file__).resolve().parents[5] / "packages" / "contracts" / "architecture.schema.json"


def build_schema() -> dict:
    schema = ArchitectureGraph.model_json_schema()
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": "Architecture", **schema}
    # The registry (not the Pydantic model) decides which component types exist.
    schema["$defs"]["Node"]["properties"]["type"]["enum"] = sorted(COMPONENTS)
    return schema


def dump(schema: dict) -> str:
    return json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
