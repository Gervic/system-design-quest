from datetime import datetime
from typing import Dict, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

from app.modules.simulation.scenarios import MAX_REQUESTS_PER_SECOND


Outcome = Literal["healthy", "degraded", "failing"]
ComponentStatus = Literal["healthy", "saturated", "overloaded", "failed", "idle", "ignored"]
BottleneckKind = Literal["overloaded", "failed", "near_capacity", "no_traffic_source"]


class ScenarioOut(BaseModel):
    id: str
    slug: str
    version: int
    name: str
    description: Optional[str]
    requests_per_second: int
    failure_count: int


class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    architecture_id: str = Field(max_length=36)
    scenario_slug: str = Field(max_length=100)
    # Optional override of the scenario's load, within bounds.
    requests_per_second: Optional[int] = Field(default=None, ge=1, le=MAX_REQUESTS_PER_SECOND)


class Metrics(BaseModel):
    offered_rps: float
    successful_rps: float
    failed_rps: float
    success_rate: float
    database_queries_per_second: float
    cache_hit_fraction: float


class ComponentResult(BaseModel):
    id: str
    type: str
    status: ComponentStatus
    capacity_rps: Optional[float]
    offered_rps: float
    processed_rps: float
    dropped_rps: float
    utilization: Optional[float]
    loss_cause: Optional[str]


class Bottleneck(BaseModel):
    component_id: Optional[str]
    component_type: Optional[str]
    kind: BottleneckKind
    utilization: Optional[float]
    offered_rps: float
    capacity_rps: Optional[float]
    lost_rps: float
    loss_cause: Optional[str]
    primary: bool


class Recommendation(BaseModel):
    code: str
    # Numbers and ids only: the frontend writes the wording (e.g. component_id, failed_components).
    params: Dict[str, Union[str, float, List[str]]]


class SimulationResult(BaseModel):
    engine_version: str
    outcome: Outcome
    metrics: Metrics
    components: List[ComponentResult]
    bottlenecks: List[Bottleneck]
    recommendations: List[Recommendation]
    assumptions: List[str]
    failed_components: List[str]
    ignored_components: List[str]


class ScenarioUsed(BaseModel):
    slug: str
    version: int
    requests_per_second: int
    failed_components: List[str]


class RunSummary(BaseModel):
    id: str
    architecture_id: str
    architecture_version_number: Optional[int]
    scenario: ScenarioUsed
    outcome: Outcome
    success_rate: float
    created_at: datetime


class RunOut(RunSummary):
    engine_version: str
    input_hash: str
    execution_time_ms: int
    result: SimulationResult
