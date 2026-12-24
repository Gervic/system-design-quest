"""Editorial workflow for AI-generated lessons.

generate -> (ready_for_review | invalid | failed) -> approve -> publish. Nothing generated is learner-visible
until an admin approves *and* publishes it, and publishing re-validates everything. Provider output is untrusted:
it is parsed with the strict schema and checked by deterministic rules before it can be reviewed."""
import logging
import time
from datetime import datetime, timedelta
from typing import Callable, List, Optional

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.models import ContentDraft, User
from app.core.utils import generate_id
from app.modules.ai.content import api_schemas, prompt_builder, validator
from app.modules.ai.content.schemas import GENERATED_SCHEMA_VERSION, GeneratedLesson, GenerationInput, Issue
from app.modules.ai.providers.content_base import ContentProvider, ContentProviderError, GenerationRequest
from app.modules.learning import service as learning

logger = logging.getLogger(__name__)

MAX_RAW_OUTPUT_CHARS = 20_000
EDITABLE = {"ready_for_review", "invalid", "approved"}
SOURCES_HEADING = {"en": "Sources", "pt-BR": "Fontes"}


class NotFoundError(Exception):
    pass


class RateLimitedError(Exception):
    pass


class WorkflowError(Exception):
    """The requested transition is not allowed. `code` is stable and machine readable."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def get_provider() -> ContentProvider:
    name = settings.CONTENT_PROVIDER
    if name == "anthropic":
        from app.modules.ai.providers.anthropic_provider import AnthropicContentProvider

        return AnthropicContentProvider()
    if name == "fake":
        from app.modules.ai.providers.fake_content import FakeContentProvider

        return FakeContentProvider()
    raise RuntimeError(f"Unknown CONTENT_PROVIDER '{name}'")


def _input_of(d: ContentDraft) -> GenerationInput:
    return GenerationInput.model_validate({
        "topic": d.topic, "level": d.level, "language": d.language, "learning_objectives": d.learning_objectives,
        "content_types": d.content_types, "approved_sources": d.approved_sources,
    })


def _issues_of(d: ContentDraft) -> List[Issue]:
    return [Issue(**i) for i in (d.validation or {}).get("issues", [])]


def _get(db: Session, draft_id: str) -> ContentDraft:
    draft = db.get(ContentDraft, draft_id)
    if draft is None:
        raise NotFoundError
    return draft


def _title(d: ContentDraft) -> Optional[str]:
    return (d.content or {}).get("title") if isinstance(d.content, dict) else None


def to_summary(d: ContentDraft) -> api_schemas.DraftSummary:
    return api_schemas.DraftSummary(
        id=d.id, status=d.status, topic=d.topic, level=d.level, language=d.language, title=_title(d),
        error_code=d.error_code, provider=d.provider, model=d.model, created_at=d.created_at,
    )


def to_out(d: ContentDraft) -> api_schemas.DraftOut:
    content = GeneratedLesson.model_validate(d.content) if d.content else None
    return api_schemas.DraftOut(
        **to_summary(d).model_dump(), learning_objectives=d.learning_objectives, content_types=d.content_types,
        approved_sources=d.approved_sources, content=content, issues=_issues_of(d), raw_output=d.raw_output,
        prompt_version=d.prompt_version, prompt_hash=d.prompt_hash, schema_version=d.schema_version, attempts=d.attempts,
        input_tokens=d.input_tokens, output_tokens=d.output_tokens, reviewed_at=d.reviewed_at,
        published_lesson_id=d.published_lesson_id,
    )


def _evaluate(lesson: GeneratedLesson, request: GenerationInput):
    issues = validator.validate_lesson(lesson, request)
    return issues, ("invalid" if validator.has_errors(issues) else "ready_for_review")


def generate_draft(
    db: Session, admin: User, payload: GenerationInput, provider: Optional[ContentProvider] = None,
    sleep: Optional[Callable[[float], None]] = None,
) -> api_schemas.DraftOut:
    now = datetime.utcnow()
    recent = db.query(func.count(ContentDraft.id)).filter(
        ContentDraft.created_by == admin.id, ContentDraft.created_at > now - timedelta(hours=1)
    ).scalar() or 0
    if recent >= settings.CONTENT_MAX_GENERATIONS_PER_HOUR:
        raise RateLimitedError

    provider = provider or get_provider()
    system, user_prompt, digest = prompt_builder.build_prompts(payload)
    request = GenerationRequest(
        system=system, user=user_prompt, schema=prompt_builder.generation_schema(),
        max_tokens=settings.CONTENT_MAX_OUTPUT_TOKENS, timeout_seconds=settings.CONTENT_TIMEOUT_SECONDS,
        request=payload.model_dump(),
    )

    # Bounded retries, only for transient provider failures (never for refusals or bad output).
    attempts, result, error = 0, None, None
    max_attempts = 1 + max(settings.CONTENT_MAX_RETRIES, 0)
    while attempts < max_attempts:
        attempts += 1
        try:
            result, error = provider.generate(request), None
            break
        except ContentProviderError as exc:
            error = exc.code
            if not exc.retryable or attempts >= max_attempts:
                break
            (sleep or time.sleep)(min(2 ** (attempts - 1), 8))
        except Exception:
            logger.exception("content provider crashed", extra={"provider": provider.name})
            error = "provider_error"
            break
    if error:
        logger.warning("content generation failed", extra={"provider": provider.name, "error": error, "attempts": attempts})

    status, content, raw, issues = "failed", None, None, []
    if result is not None:
        data, issues = validator.parse_output(result.text)
        lesson = None
        if data is not None:
            lesson, issues = validator.parse_lesson(data)
        if lesson is None:
            status, raw = "invalid", result.text[:MAX_RAW_OUTPUT_CHARS]
        else:
            issues, status = _evaluate(lesson, payload)
            content = lesson.model_dump()

    draft = ContentDraft(
        id=generate_id(), created_by=admin.id, topic=payload.topic, level=payload.level, language=payload.language,
        learning_objectives=payload.learning_objectives, content_types=payload.content_types,
        approved_sources=[s.model_dump() for s in payload.approved_sources], status=status, content=content, raw_output=raw,
        validation=validator.issues_json(issues), error_code=error, provider=provider.name,
        model=result.model if result else None, prompt_version=prompt_builder.PROMPT_VERSION, prompt_hash=digest,
        schema_version=GENERATED_SCHEMA_VERSION, attempts=attempts,
        input_tokens=result.input_tokens if result else None, output_tokens=result.output_tokens if result else None,
        created_at=now, updated_at=now,
    )
    db.add(draft)
    db.commit()
    return to_out(draft)


def list_drafts(db: Session, admin: User, status: Optional[str], limit: int, offset: int) -> List[api_schemas.DraftSummary]:
    query = db.query(ContentDraft)
    if status:
        query = query.filter(ContentDraft.status == status)
    rows = query.order_by(ContentDraft.created_at.desc(), ContentDraft.id).offset(offset).limit(limit).all()
    return [to_summary(d) for d in rows]


def get_draft(db: Session, admin: User, draft_id: str) -> api_schemas.DraftOut:
    return to_out(_get(db, draft_id))


def update_draft(db: Session, admin: User, draft_id: str, lesson: GeneratedLesson) -> api_schemas.DraftOut:
    draft = _get(db, draft_id)
    if draft.status not in EDITABLE:
        raise WorkflowError("not_editable")
    issues, status = _evaluate(lesson, _input_of(draft))
    # An edit is a new unreviewed version: any earlier approval no longer applies.
    draft.content, draft.validation, draft.status = lesson.model_dump(), validator.issues_json(issues), status
    draft.raw_output, draft.reviewed_by, draft.reviewed_at = None, None, None
    db.commit()
    return to_out(draft)


def approve_draft(db: Session, admin: User, draft_id: str) -> api_schemas.DraftOut:
    draft = _get(db, draft_id)
    if draft.status != "ready_for_review":
        raise WorkflowError("has_errors" if draft.status == "invalid" else "not_reviewable")
    draft.status, draft.reviewed_by, draft.reviewed_at = "approved", admin.id, datetime.utcnow()
    db.commit()
    return to_out(draft)


def reject_draft(db: Session, admin: User, draft_id: str) -> api_schemas.DraftOut:
    draft = _get(db, draft_id)
    if draft.status not in {"ready_for_review", "invalid", "approved"}:
        raise WorkflowError("not_reviewable")
    draft.status, draft.reviewed_by, draft.reviewed_at = "rejected", admin.id, datetime.utcnow()
    db.commit()
    return to_out(draft)


def publish_draft(db: Session, admin: User, draft_id: str, payload: api_schemas.PublishRequest) -> api_schemas.PublishOut:
    draft = _get(db, draft_id)
    if draft.status != "approved":
        raise WorkflowError("not_approved")  # also makes a repeated publish a no-op conflict
    lesson = GeneratedLesson.model_validate(draft.content)
    request = _input_of(draft)
    if validator.has_errors(validator.validate_lesson(lesson, request)):
        raise WorkflowError("has_errors")  # defence in depth: re-check right before publishing

    blocks = [b.model_dump() for b in lesson.blocks]
    sources = {s.id: s.title for s in request.approved_sources}
    cited = [sources[r] for r in lesson.references if r in sources]
    if cited:  # keep attribution visible to learners
        blocks += [{"type": "heading", "text": SOURCES_HEADING[draft.language]}, {"type": "list", "items": cited}]
    content = {"schema_version": 1, "learning_objectives": lesson.learning_objectives, "blocks": blocks}
    try:
        lesson_id = learning.publish_lesson_content(
            db, module_slug=payload.module_slug, lesson_slug=payload.lesson_slug, language=draft.language, title=lesson.title,
            content=content, quiz=lesson.quiz.model_dump(), order=payload.order, generation_model=draft.model,
            generation_prompt_hash=draft.prompt_hash,
        )
        draft.status, draft.published_lesson_id, draft.reviewed_by, draft.reviewed_at = "published", lesson_id, admin.id, datetime.utcnow()
        db.commit()
    except learning.PublishConflictError as exc:
        db.rollback()
        raise WorkflowError(exc.code)
    except IntegrityError:
        db.rollback()
        raise WorkflowError("slug_taken")
    return api_schemas.PublishOut(status="published", lesson_id=lesson_id)
