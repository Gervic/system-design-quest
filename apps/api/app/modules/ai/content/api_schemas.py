from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.modules.ai.content.schemas import ApprovedSource, GeneratedLesson, Issue

DraftStatus = Literal["ready_for_review", "invalid", "failed", "approved", "rejected", "published"]


class DraftSummary(BaseModel):
    id: str
    status: DraftStatus
    topic: str
    level: str
    language: str
    title: Optional[str]
    error_code: Optional[str]
    provider: str
    model: Optional[str]
    created_at: datetime


class DraftOut(DraftSummary):
    learning_objectives: List[str]
    content_types: List[Literal["text", "analogy", "quiz", "challenge"]]
    approved_sources: List[ApprovedSource]
    content: Optional[GeneratedLesson]
    issues: List[Issue]
    raw_output: Optional[str]
    prompt_version: str
    prompt_hash: str
    schema_version: str
    attempts: int
    input_tokens: Optional[int]
    output_tokens: Optional[int]
    reviewed_at: Optional[datetime]
    published_lesson_id: Optional[str]


class UpdateDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    content: GeneratedLesson


class PublishRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    module_slug: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,99}$")
    lesson_slug: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{1,99}$")
    order: Optional[int] = Field(default=None, ge=1, le=1000)


class PublishOut(BaseModel):
    status: Literal["published"]
    lesson_id: str
