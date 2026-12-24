"""Library-independent architecture graph contract (schema_version "1.0").

The React Flow canvas is only a view of this document. Position is layout data and is kept
separate from the semantic `config`. This module is also the canonical source of
packages/contracts/architecture.schema.json (see scripts/export_architecture_schema.py).
"""
import math
from typing import Dict, List, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_NODES = 100
MAX_EDGES = 300
MAX_COORDINATE = 100_000
ID_PATTERN = r"^[A-Za-z0-9_-]{1,64}$"

ConfigValue = Union[bool, int, float, str]


class Position(BaseModel):
    model_config = ConfigDict(extra="forbid")
    x: float
    y: float

    @field_validator("x", "y")
    @classmethod
    def _bounded(cls, v: float) -> float:
        if not math.isfinite(v) or abs(v) > MAX_COORDINATE:
            raise ValueError("coordinate out of range")
        return v


class Node(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=ID_PATTERN)
    type: str = Field(min_length=1, max_length=50)  # validated against the registry, not an enum
    position: Position
    config: Dict[str, ConfigValue] = Field(default_factory=dict, max_length=20)


class Edge(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=ID_PATTERN)
    source: str = Field(pattern=ID_PATTERN)
    target: str = Field(pattern=ID_PATTERN)


class ArchitectureGraph(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal["1.0"]
    nodes: List[Node] = Field(max_length=MAX_NODES)
    edges: List[Edge] = Field(max_length=MAX_EDGES)


EMPTY_GRAPH = {"schema_version": "1.0", "nodes": [], "edges": []}
