"""Deterministic quality checks for generated lessons (no LLM involved).

Structure comes from Pydantic. These checks add what a schema cannot express: plain text only, no links,
quiz consistency, references limited to approved sources, beginner-friendliness signals and a language
heuristic. Errors block review; warnings are guidance for the editor."""
import json
import re
from typing import Any, Dict, Iterable, List, Tuple

from pydantic import ValidationError

from app.modules.ai.content.schemas import GeneratedLesson, GenerationInput, Issue

MIN_BLOCKS = 3
MARKUP = re.compile(r"[<>]")
LINK = re.compile(r"(https?://|www\.|ftp://)", re.I)
UNSUPPORTED_CLAIM = re.compile(r"\b\d+([.,]\d+)?\s?(%|x faster|times faster|ms\b|req/s)", re.I)
EN_WORDS = {"the", "and", "is", "are", "of", "to", "in", "that", "it", "for", "with", "this", "you", "your"}
PT_WORDS = {"o", "os", "as", "de", "do", "da", "e", "que", "um", "uma", "para", "com", "em", "não", "é", "você", "seu", "sua"}


def parse_output(text: str) -> Tuple[Any, List[Issue]]:
    """JSON text -> object, or an issue when the output is not JSON."""
    try:
        return json.loads(text), []
    except (ValueError, TypeError):
        return None, [Issue(code="malformed_json", severity="error")]


def parse_lesson(data: Any) -> Tuple[GeneratedLesson, List[Issue]]:
    try:
        return GeneratedLesson.model_validate(data), []
    except ValidationError as exc:
        issues = [Issue(code="schema_invalid", severity="error", path=".".join(str(p) for p in e["loc"])[:120]) for e in exc.errors()[:20]]
        return None, issues  # type: ignore[return-value]


def _texts(lesson: GeneratedLesson) -> Iterable[Tuple[str, str]]:
    yield "title", lesson.title
    for i, o in enumerate(lesson.learning_objectives):
        yield f"learning_objectives.{i}", o
    for i, b in enumerate(lesson.blocks):
        if b.type in ("heading", "paragraph", "callout"):
            yield f"blocks.{i}.text", b.text
        elif b.type == "list":
            for j, item in enumerate(b.items):
                yield f"blocks.{i}.items.{j}", item
        elif b.type == "glossary":
            yield f"blocks.{i}.term", b.term
            yield f"blocks.{i}.definition", b.definition
    yield "quiz.title", lesson.quiz.title
    for i, q in enumerate(lesson.quiz.questions):
        yield f"quiz.questions.{i}.text", q.text
        yield f"quiz.questions.{i}.explanation", q.explanation
        for j, opt in enumerate(q.options):
            yield f"quiz.questions.{i}.options.{j}", opt


# Only a heuristic (ambiguous words such as "a" are left out); it produces a warning for the editor, never an error.
def _language_looks_wrong(language: str, texts: List[str]) -> bool:
    words = re.findall(r"[a-zà-ÿ]+", " ".join(texts).lower())
    if len(words) < 30:
        return False
    en = sum(w in EN_WORDS for w in words)
    pt = sum(w in PT_WORDS for w in words)
    return (language == "pt-BR" and en > pt * 1.25) or (language == "en" and pt > en * 1.25)


def validate_lesson(lesson: GeneratedLesson, request: GenerationInput) -> List[Issue]:
    issues: List[Issue] = []
    texts = list(_texts(lesson))

    for path, text in texts:
        if MARKUP.search(text):
            issues.append(Issue(code="disallowed_markup", severity="error", path=path))
        if LINK.search(text):
            issues.append(Issue(code="disallowed_link", severity="error", path=path))
        if UNSUPPORTED_CLAIM.search(text):
            issues.append(Issue(code="unsupported_numeric_claim", severity="warning", path=path))

    if len(lesson.blocks) < MIN_BLOCKS:
        issues.append(Issue(code="too_few_blocks", severity="error", path="blocks"))
    if not any(b.type == "paragraph" for b in lesson.blocks):
        issues.append(Issue(code="no_explanation", severity="error", path="blocks"))

    wants = set(request.content_types)
    if "quiz" in wants and len(lesson.quiz.questions) < 2:
        issues.append(Issue(code="quiz_too_short", severity="error", path="quiz.questions"))
    for i, q in enumerate(lesson.quiz.questions):
        base = f"quiz.questions.{i}"
        options = [o.strip().lower() for o in q.options]
        if any(not o for o in options):
            issues.append(Issue(code="empty_option", severity="error", path=base))
        if len(set(options)) != len(options):
            issues.append(Issue(code="duplicate_options", severity="error", path=base))
        if q.correct_index >= len(q.options):
            issues.append(Issue(code="correct_index_out_of_range", severity="error", path=base))
        if q.type == "true_false" and len(q.options) != 2:
            issues.append(Issue(code="true_false_needs_two_options", severity="error", path=base))

    allowed = {s.id for s in request.approved_sources}
    for i, ref in enumerate(lesson.references):
        if ref not in allowed:
            issues.append(Issue(code="unknown_reference", severity="error", path=f"references.{i}"))

    if "analogy" in wants and not any(b.type == "callout" and b.variant == "analogy" for b in lesson.blocks):
        issues.append(Issue(code="missing_analogy", severity="warning", path="blocks"))
    if request.level == "beginner" and not any(b.type == "glossary" for b in lesson.blocks):
        issues.append(Issue(code="no_glossary_for_beginner", severity="warning", path="blocks"))
    if len(lesson.learning_objectives) != len(request.learning_objectives):
        issues.append(Issue(code="objectives_changed", severity="warning", path="learning_objectives"))
    if _language_looks_wrong(request.language, [t for _, t in texts]):
        issues.append(Issue(code="language_mismatch", severity="warning", path="blocks"))
    return issues


def has_errors(issues: List[Issue]) -> bool:
    return any(i.severity == "error" for i in issues)


def issues_json(issues: List[Issue]) -> Dict[str, Any]:
    return {"issues": [i.model_dump() for i in issues]}
