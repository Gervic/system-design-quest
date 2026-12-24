from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.architecture.graph import ArchitectureGraph


def _clean_title(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("title must not be blank")
    return v


class IssueOut(BaseModel):
    # Responses always carry every field: defaults are marked required in the published schema.
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)
    code: str
    severity: Literal["error", "warning"]
    node_id: Optional[str] = None
    edge_id: Optional[str] = None
    params: Dict[str, Any] = Field(default_factory=dict)


class MissionCheckOut(BaseModel):
    rule: str
    met: bool


class ProjectCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    mission_id: Optional[str] = Field(default=None, max_length=36)
    architecture: Optional[ArchitectureGraph] = None

    _title = field_validator("title")(_clean_title)


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)
    architecture: ArchitectureGraph

    @field_validator("title")
    @classmethod
    def _title(cls, v: Optional[str]) -> Optional[str]:
        return _clean_title(v) if v is not None else v


class ValidateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    architecture: ArchitectureGraph
    mission_id: Optional[str] = Field(default=None, max_length=36)


class ValidationOut(BaseModel):
    valid: bool  # no errors; warnings do not make a graph invalid
    issues: List[IssueOut]
    mission_checks: List[MissionCheckOut]


class ProjectSummary(BaseModel):
    id: str
    title: str
    description: Optional[str]
    mission_id: Optional[str]
    version_number: int
    updated_at: datetime


class ProjectOut(ProjectSummary):
    created_at: datetime
    architecture: ArchitectureGraph
    issues: List[IssueOut]
    mission_checks: List[MissionCheckOut]


class ConfigFieldOut(BaseModel):
    name: str
    kind: Literal["int", "float", "enum"]
    unit: Optional[str]
    default: Any
    minimum: Optional[float]
    maximum: Optional[float]
    choices: List[str]


class ComponentOut(BaseModel):
    type: str
    category: str
    simulated: bool
    connects_to: List[str]
    config: List[ConfigFieldOut]
