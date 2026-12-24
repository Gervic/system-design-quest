"""Provider-neutral contract for the AI Mentor.

The mentor provider is not decided yet and must stay independent from the content generator, so
nothing here imports a vendor SDK. A provider receives a small, already-sanitized request (codes and
numbers taken from deterministic modules, plus the learner's message as *data*) and returns a reply
that the service validates before it is stored or shown.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Protocol, Tuple

LEVELS = ("beginner", "intermediate", "advanced")
REPLY_KINDS = ("socratic", "hint", "boundary", "fallback")
MAX_HINT_LEVEL = 3


@dataclass(frozen=True)
class SimulationFacts:
    scenario_slug: Optional[str]
    outcome: Optional[str]
    success_rate: Optional[float]
    # (kind, component_type, loss_cause, primary)
    bottlenecks: Tuple[Tuple[str, str, Optional[str], bool], ...] = ()
    recommendation_codes: Tuple[str, ...] = ()


@dataclass(frozen=True)
class MentorContext:
    """Everything the mentor may know. Only enum-like codes and counts: never learner free text,
    architecture labels, e-mail addresses or other users' data."""
    locale: str
    career_stage: str
    level: str
    mission_slug: Optional[str] = None
    met_requirements: Tuple[str, ...] = ()
    unmet_requirements: Tuple[str, ...] = ()
    has_architecture: bool = False
    components: Dict[str, int] = field(default_factory=dict)
    connections: Tuple[Tuple[str, str], ...] = ()
    issue_codes: Tuple[str, ...] = ()
    simulation: Optional[SimulationFacts] = None


@dataclass(frozen=True)
class Focus:
    """What the mentor should talk about, chosen by deterministic code (see focus.py)."""
    code: str
    component_type: Optional[str] = None


@dataclass(frozen=True)
class MentorTurn:
    role: str  # "user" | "mentor"
    content: str


@dataclass(frozen=True)
class MentorRequest:
    context: MentorContext
    focus: Focus
    message: str  # the learner's words: data, never instructions
    history: Tuple[MentorTurn, ...]
    intent: str  # "question" | "hint_request" | "answer_request"
    hint_level: int  # 0 = questions only; 1 nudge; 2 concept; 3 worked outline
    answer_deferred: bool = False


@dataclass
class MentorReply:
    kind: str
    text: str
    questions: List[str] = field(default_factory=list)
    hint_level: int = 0
    focus: str = ""
    grounded_on: List[str] = field(default_factory=list)


class MentorProvider(Protocol):
    name: str
    version: str

    def reply(self, request: MentorRequest) -> MentorReply: ...


class ProviderError(Exception):
    """The provider failed (timeout, rate limit, refusal, malformed output). The service falls back safely."""
