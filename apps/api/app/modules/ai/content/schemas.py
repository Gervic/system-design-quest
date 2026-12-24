"""Contracts of the AI Content Engine.

`GenerationInput` is what an editor asks for. `GeneratedLesson` is the structured output we require from a
model and then validate: model output is untrusted, so it is parsed with this strict schema and checked by
`validator.py` before it can even be reviewed. Plain text only (no HTML, no links).
"""
from typing import List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing_extensions import Annotated

GENERATED_SCHEMA_VERSION = "1.0"
LEVELS = ("beginner", "intermediate", "advanced")
LANGUAGES = ("en", "pt-BR")
CONTENT_TYPES = ("text", "analogy", "quiz", "challenge")

_TOPIC = r"^[a-z0-9][a-z0-9_-]{1,99}$"


class ApprovedSource(BaseModel):
    """Curated reference metadata supplied by the editor. The model may cite only these ids."""
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,40}$")
    title: str = Field(min_length=1, max_length=200)
    url: Optional[str] = Field(default=None, max_length=300, pattern=r"^https://")


class GenerationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    topic: str = Field(pattern=_TOPIC)
    level: Literal["beginner", "intermediate", "advanced"]
    language: Literal["en", "pt-BR"]
    learning_objectives: List[str] = Field(min_length=1, max_length=5)
    content_types: List[Literal["text", "analogy", "quiz", "challenge"]] = Field(default_factory=lambda: ["text", "analogy", "quiz"], min_length=1, max_length=4)
    approved_sources: List[ApprovedSource] = Field(default_factory=list, max_length=10)

    @field_validator("learning_objectives")
    @classmethod
    def _objectives(cls, v: List[str]) -> List[str]:
        cleaned = [" ".join(o.split()) for o in v]
        if any(not (5 <= len(o) <= 200) for o in cleaned):
            raise ValueError("each objective must have 5 to 200 characters")
        if any(ch in o for o in cleaned for ch in "<>"):
            raise ValueError("objectives must be plain text")
        return cleaned

    @field_validator("content_types")
    @classmethod
    def _unique_types(cls, v):
        return list(dict.fromkeys(v))


# ---- Output contract (also used to build the JSON Schema handed to the provider) ----
class HeadingBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["heading"]
    text: str = Field(min_length=1, max_length=200)


class ParagraphBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["paragraph"]
    text: str = Field(min_length=1, max_length=1500)


class ListBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["list"]
    items: List[str] = Field(min_length=1, max_length=10)


class CalloutBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["callout"]
    variant: Literal["analogy", "note", "example"]
    text: str = Field(min_length=1, max_length=1000)


class GlossaryBlock(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["glossary"]
    term: str = Field(min_length=1, max_length=80)
    definition: str = Field(min_length=1, max_length=400)


Block = Annotated[Union[HeadingBlock, ParagraphBlock, ListBlock, CalloutBlock, GlossaryBlock], Field(discriminator="type")]


class QuizQuestionOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=400)
    type: Literal["multiple_choice", "true_false"]
    options: List[str] = Field(min_length=2, max_length=5)
    correct_index: int = Field(ge=0, le=4)
    explanation: str = Field(min_length=1, max_length=600)


class QuizOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=120)
    questions: List[QuizQuestionOut] = Field(min_length=1, max_length=8)


class GeneratedLesson(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_serialization_defaults_required=True)
    title: str = Field(min_length=1, max_length=120)
    learning_objectives: List[str] = Field(min_length=1, max_length=5)
    blocks: List[Block] = Field(min_length=1, max_length=40)
    quiz: QuizOut
    # ids of ApprovedSource entries only; the model cannot invent references
    references: List[str] = Field(default_factory=list, max_length=10)


class Issue(BaseModel):
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)
    code: str
    severity: Literal["error", "warning"]
    path: Optional[str] = None
