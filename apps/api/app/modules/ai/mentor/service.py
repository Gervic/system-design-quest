"""AI Mentor use case. Provider-neutral: the provider only turns a sanitized request into a reply.

Hard rules (see CLAUDE.md 7.6): the mentor never grants XP, unlocks or completes missions, edits
architectures or changes simulation results. This module therefore only writes mentor sessions and
messages, and everything the provider returns is validated before it is stored or shown.
"""
import logging
from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.models import MentorMessage, MentorSession, User
from app.core.utils import generate_id
from app.modules.ai.mentor import context as ctx_mod
from app.modules.ai.mentor import intents, safety, schemas, templates
from app.modules.ai.mentor.focus import select_focus
from app.modules.ai.providers.base import MAX_HINT_LEVEL, MentorProvider, MentorReply, MentorRequest, MentorTurn, ProviderError
from app.modules.ai.providers.rule_based import RuleBasedMentor

logger = logging.getLogger(__name__)

MAX_STORED_CHARS = 2000
MAX_HISTORY_CHARS = 500


class NotFoundError(Exception):
    pass


class RateLimitedError(Exception):
    pass


class SessionFullError(Exception):
    pass


def get_provider() -> MentorProvider:
    """The configured provider. Only the rule-based one exists until a provider is chosen (see ADR/README)."""
    if settings.MENTOR_PROVIDER == "rule_based":
        return RuleBasedMentor()
    raise RuntimeError(f"Unknown MENTOR_PROVIDER '{settings.MENTOR_PROVIDER}'")


def _owned_session(db: Session, user: User, session_id: str) -> MentorSession:
    session = db.get(MentorSession, session_id)
    if session is None or session.user_id != user.id:
        raise NotFoundError
    return session


def _count_recent_user_messages(db: Session, user: User, now: datetime) -> int:
    return (
        db.query(func.count(MentorMessage.id))
        .join(MentorSession, MentorSession.id == MentorMessage.session_id)
        .filter(MentorSession.user_id == user.id, MentorMessage.role == "user", MentorMessage.created_at > now - timedelta(hours=1))
        .scalar()
        or 0
    )


def _history(db: Session, session: MentorSession) -> tuple:
    rows = (
        db.query(MentorMessage).filter_by(session_id=session.id)
        .order_by(MentorMessage.created_at.desc(), MentorMessage.id).limit(settings.MENTOR_HISTORY_TURNS).all()
    )
    return tuple(MentorTurn(r.role, (r.content or "")[:MAX_HISTORY_CHARS]) for r in reversed(rows))


def _boundary(intent: str, locale: str) -> MentorReply:
    loc = locale if locale in templates.LOCALES else "en"
    return MentorReply("boundary", templates.BOUNDARY[loc][intent], [], 0, "boundary", [f"intent:{intent}"])


def _fallback(locale: str) -> MentorReply:
    loc = locale if locale in templates.LOCALES else "en"
    return MentorReply("fallback", templates.FALLBACK[loc], [], 0, "fallback", [])


def _stored_text(reply: MentorReply) -> str:
    lines = [reply.text] + [f"- {q}" for q in reply.questions]
    return "\n".join(lines)[:MAX_STORED_CHARS]


def send_message(db: Session, user: User, payload: schemas.MessageIn, provider: Optional[MentorProvider] = None) -> schemas.MessageOut:
    provider = provider or get_provider()
    now = datetime.utcnow()

    if payload.session_id:
        session = _owned_session(db, user, payload.session_id)
        mission_id, architecture_id = session.mission_id, session.architecture_id
    else:
        session, mission_id, architecture_id = None, payload.mission_id, payload.architecture_id

    try:
        context = ctx_mod.build_context(db, user, mission_id, architecture_id, payload.language)
    except ctx_mod.ContextNotFoundError:
        raise NotFoundError

    if _count_recent_user_messages(db, user, now) >= settings.MENTOR_MAX_MESSAGES_PER_HOUR:
        raise RateLimitedError
    if session is None:
        session = MentorSession(id=generate_id(), user_id=user.id, mission_id=mission_id, architecture_id=architecture_id,
                                context={"hint_level": 0, "last_focus": None}, created_at=now)
        db.add(session)
        db.flush()
    elif (db.query(func.count(MentorMessage.id)).filter_by(session_id=session.id).scalar() or 0) >= settings.MENTOR_MAX_MESSAGES_PER_SESSION:
        raise SessionFullError

    state = dict(session.context or {})
    history = _history(db, session)
    intent = intents.classify(payload.message)
    focus = select_focus(context)

    # Progressive hints are per topic: a new focus starts again from questions only.
    level = int(state.get("hint_level", 0)) if state.get("last_focus") == focus.code else 0
    deferred = False
    provider_intent = "question"
    if intent == "hint_request":
        level, provider_intent = min(level + 1, MAX_HINT_LEVEL), "hint_request"
    elif intent == "answer_request":
        provider_intent = "answer_request"
        if level < 2:  # the full outline is only offered after two nudges on the same topic
            level, deferred = level + 1, True
        else:
            level = MAX_HINT_LEVEL

    reply: Optional[MentorReply]
    if intent in ("injection", "grant", "unsafe"):
        reply = _boundary(intent, context.locale)  # never reaches the provider
    else:
        try:
            raw = provider.reply(MentorRequest(context, focus, payload.message, history, provider_intent, level, deferred))
            reply = safety.sanitize(raw)
        except ProviderError:
            logger.warning("mentor provider failed", extra={"provider": provider.name})
            reply = None
        except Exception:  # an unexpected provider bug must not break the learner's session
            logger.exception("mentor provider crashed", extra={"provider": provider.name})
            reply = None
    if reply is None:
        reply = _fallback(context.locale)

    # Persist only what continuity needs: the learner's text, the reply and which provider/template produced it.
    db.add(MentorMessage(id=generate_id(), session_id=session.id, role="user", content=payload.message[:schemas.MAX_MESSAGE_CHARS],
                         created_at=now))
    db.add(MentorMessage(id=generate_id(), session_id=session.id, role="mentor", content=_stored_text(reply),
                         model_used=provider.name, model_version=provider.version, tokens_used=None,
                         created_at=now + timedelta(microseconds=1)))
    if reply.kind in ("socratic", "hint"):
        session.context = {"hint_level": reply.hint_level, "last_focus": focus.code}
    session.updated_at = now
    db.commit()

    return schemas.MessageOut(
        session_id=session.id,
        reply=schemas.ReplyOut(
            kind=reply.kind, text=reply.text, questions=reply.questions, hint_level=reply.hint_level, focus=reply.focus,
            grounded_on=reply.grounded_on, source="rule_based" if provider.name == "rule_based" else "llm",
        ),
    )


def get_session(db: Session, user: User, session_id: str) -> schemas.SessionOut:
    session = _owned_session(db, user, session_id)
    rows = db.query(MentorMessage).filter_by(session_id=session.id).order_by(MentorMessage.created_at, MentorMessage.id).all()
    return schemas.SessionOut(
        id=session.id, mission_id=session.mission_id, architecture_id=session.architecture_id, created_at=session.created_at,
        messages=[schemas.HistoryMessage(role=r.role, content=r.content, created_at=r.created_at) for r in rows if r.role in ("user", "mentor")],
    )


def delete_session(db: Session, user: User, session_id: str) -> None:
    """Retention: learners can delete a conversation at any time (messages cascade)."""
    session = _owned_session(db, user, session_id)
    db.delete(session)
    db.commit()
