"""Versioned scenario definitions (source of truth, kept in version control).

The `scenarios` table mirrors these so runs can reference a row; a run also stores a snapshot of
the parameters it used, so changing a scenario later never alters a past result.
Numbers are teaching parameters, not measurements of real systems.
"""
from typing import List

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.architecture.catalog import COMPONENTS

MAX_REQUESTS_PER_SECOND = 100_000


class FailureRule(BaseModel):
    """Fail the first `count` components (ordered by id) whose type is in `component_types`."""

    model_config = ConfigDict(extra="forbid")
    component_types: List[str] = Field(min_length=1, max_length=5)
    count: int = Field(default=1, ge=1, le=10)

    @field_validator("component_types")
    @classmethod
    def _known(cls, v: List[str]) -> List[str]:
        unknown = [t for t in v if t not in COMPONENTS]
        if unknown:
            raise ValueError(f"unknown component types: {unknown}")
        return sorted(set(v))


class ScenarioParams(BaseModel):
    model_config = ConfigDict(extra="forbid")
    requests_per_second: int = Field(ge=1, le=MAX_REQUESTS_PER_SECOND)  # offered load across all clients
    failures: List[FailureRule] = Field(default_factory=list, max_length=5)


_APP = ["api_server", "server"]

SCENARIOS = [
    {
        "slug": "steady-traffic", "version": 1, "name": "Steady traffic",
        "description": "A normal day: a modest, constant number of requests per second.",
        "parameters": {"requests_per_second": 300, "failures": []},
    },
    {
        "slug": "growing-traffic", "version": 1, "name": "Growing traffic",
        "description": "The app became popular: five times more requests per second than usual.",
        "parameters": {"requests_per_second": 1500, "failures": []},
    },
    {
        "slug": "popular-pages", "version": 1, "name": "Popular pages",
        "description": "Many visitors ask for data at once: 1,500 requests per second, and each one needs information.",
        "parameters": {"requests_per_second": 1500, "failures": []},
    },
    {
        "slug": "traffic-spike", "version": 1, "name": "Traffic spike",
        "description": "Sudden growth: ten times more requests per second than usual.",
        "parameters": {"requests_per_second": 3000, "failures": []},
    },
    {
        "slug": "peak-server-failure", "version": 1, "name": "Peak traffic with a server down",
        "description": "Busy traffic (1,500 requests per second) and one application server stops working.",
        "parameters": {"requests_per_second": 1500, "failures": [{"component_types": _APP, "count": 1}]},
    },
    {
        "slug": "server-failure", "version": 1, "name": "Application server failure",
        "description": "Normal traffic, but one application server stops working.",
        "parameters": {"requests_per_second": 300, "failures": [{"component_types": _APP, "count": 1}]},
    },
    {
        "slug": "database-failure", "version": 1, "name": "Database failure",
        "description": "Normal traffic, but the database stops responding.",
        "parameters": {"requests_per_second": 300, "failures": [{"component_types": ["sql_database"], "count": 1}]},
    },
]

# Validate the definitions at import time: a typo here must fail fast, not at run time.
for _s in SCENARIOS:
    ScenarioParams.model_validate(_s["parameters"])
