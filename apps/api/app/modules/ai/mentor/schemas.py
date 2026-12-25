from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_MESSAGE_CHARS = 1000


class MessageIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_CHARS)
    session_id: Optional[str] = Field(default=None, max_length=36)
    mission_id: Optional[str] = Field(default=None, max_length=36)
    architecture_id: Optional[str] = Field(default=None, max_length=36)
    # The language the learner is browsing in; the reply uses it instead of the profile preference when given.
    language: Optional[Literal["en", "pt-BR"]] = None

    @field_validator("message")
    @classmethod
    def _not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("message must not be blank")
        return v.strip()


class ReplyOut(BaseModel):
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)
    kind: Literal["socratic", "hint", "boundary", "fallback"]
    text: str
    questions: List[str]
    hint_level: int
    focus: str
    # Deterministic facts the reply is grounded on, kept apart from the suggestion text.
    grounded_on: List[str]
    # Everything the mentor says is a suggestion; it never grades, grants XP or changes progress.
    source: Literal["rule_based", "llm"]
    is_evaluation: Literal[False] = False


class MessageOut(BaseModel):
    session_id: str
    reply: ReplyOut


class HistoryMessage(BaseModel):
    role: Literal["user", "mentor"]
    content: str
    created_at: datetime


class SessionOut(BaseModel):
    id: str
    mission_id: Optional[str]
    architecture_id: Optional[str]
    created_at: datetime
    messages: List[HistoryMessage]
