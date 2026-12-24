"""Treat provider output as untrusted: bound it, strip markup and fall back safely."""
import re
from dataclasses import replace
from typing import Optional

from app.modules.ai.providers.base import MAX_HINT_LEVEL, REPLY_KINDS, MentorReply

MAX_TEXT = 1200
MAX_QUESTIONS = 4
MAX_QUESTION = 300
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_MARKUP = re.compile(r"[<>]")


def _clean(text: str, limit: int) -> str:
    text = _MARKUP.sub("", _CONTROL.sub("", str(text))).strip()
    return text[:limit].rstrip()


def sanitize(reply: MentorReply) -> Optional[MentorReply]:
    """Returns a safe copy, or None when the reply cannot be used (caller then uses the fallback)."""
    if reply is None or reply.kind not in REPLY_KINDS:
        return None
    text = _clean(reply.text, MAX_TEXT)
    questions = [q for q in (_clean(q, MAX_QUESTION) for q in list(reply.questions)[:MAX_QUESTIONS]) if q]
    if not text and not questions:
        return None
    level = reply.hint_level if isinstance(reply.hint_level, int) and 0 <= reply.hint_level <= MAX_HINT_LEVEL else 0
    focus = re.sub(r"[^a-z_]", "", str(reply.focus))[:50]
    grounded = [re.sub(r"[^a-z0-9_:.\-]", "", str(g))[:60] for g in list(reply.grounded_on)[:10]]
    return replace(reply, text=text, questions=questions, hint_level=level, focus=focus, grounded_on=grounded)
