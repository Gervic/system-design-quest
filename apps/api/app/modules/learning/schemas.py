from datetime import datetime
from typing import List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field
from typing_extensions import Annotated


# ---- Lesson content (versioned JSON contract; plain text only, no HTML) ----
class HeadingBlock(BaseModel):
    type: Literal["heading"]
    text: str


class ParagraphBlock(BaseModel):
    type: Literal["paragraph"]
    text: str


class ListBlock(BaseModel):
    type: Literal["list"]
    items: List[str]


class CalloutBlock(BaseModel):
    type: Literal["callout"]
    variant: Literal["analogy", "note", "example"]
    text: str


class GlossaryBlock(BaseModel):
    type: Literal["glossary"]
    term: str
    definition: str


ContentBlock = Annotated[
    Union[HeadingBlock, ParagraphBlock, ListBlock, CalloutBlock, GlossaryBlock],
    Field(discriminator="type"),
]

CONTENT_SCHEMA_VERSION = 1


class LessonContent(BaseModel):
    model_config = ConfigDict(json_schema_serialization_defaults_required=True)
    schema_version: Literal[1]
    learning_objectives: List[str] = []
    blocks: List[ContentBlock]


# ---- Responses ----
class LessonSummary(BaseModel):
    id: str
    slug: str
    title: str
    status: Literal["not_started", "in_progress", "completed"]


class ModuleOut(BaseModel):
    id: str
    slug: str
    name: str
    description: Optional[str]
    lessons: List[LessonSummary]


class TrackOut(BaseModel):
    id: str
    slug: str
    name: str
    description: Optional[str]
    modules: List[ModuleOut]


class QuizSummary(BaseModel):
    id: str
    title: Optional[str]


class LessonOut(BaseModel):
    id: str
    slug: str
    title: str
    language: str
    content: LessonContent
    status: Literal["not_started", "in_progress", "completed"]
    quiz: Optional[QuizSummary]


class LessonCompleteOut(BaseModel):
    status: Literal["completed"]
    xp_awarded: int
    total_xp: int


class QuestionOut(BaseModel):
    """A question as shown to the learner. Never includes the answer key."""

    id: str
    text: str
    type: str
    options: List[str]


class QuizOut(BaseModel):
    id: str
    title: Optional[str]
    lesson_id: str
    questions: List[QuestionOut]


class AttemptIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    # {question_id: selected option index as a string}
    answers: dict[str, str] = Field(max_length=100)


class QuestionResult(BaseModel):
    question_id: str
    correct: bool
    correct_option: int
    explanation: Optional[str]


class AttemptOut(BaseModel):
    id: str
    score: float
    passed: bool
    xp_awarded: int
    total_xp: int
    completed_at: datetime
    results: List[QuestionResult]


class ProgressOut(BaseModel):
    total_xp: int
    current_career_level: str
    level: int
    xp_into_level: int
    xp_per_level: int
    next_career_level: Optional[str]
    xp_to_next_career_level: Optional[int]
    lessons_completed: int
    lessons_total: int
    completed_lesson_ids: List[str]
    passed_quiz_ids: List[str]
