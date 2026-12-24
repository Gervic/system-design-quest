"""XP rules. The backend is the only authority for granting XP (see CLAUDE.md 7.3)."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.models import Profile, XPEvent
from app.core.utils import generate_id

XP_LESSON_COMPLETED = 20
XP_QUIZ_PASSED = 30


def grant_xp(
    db: Session, user_id: str, event_type: str, source_id: str, amount: int, description: str
) -> bool:
    """Grant XP once per (user, event_type, source_id).

    Returns True if XP was awarded, False if it had already been granted. Safe to retry and
    safe under concurrency: the unique constraint on xp_events is the final arbiter. The caller
    owns the outer transaction; the event and the profile balance are written together.
    """
    event = XPEvent(
        id=generate_id(),
        user_id=user_id,
        event_type=event_type,
        source_id=source_id,
        xp_amount=amount,
        description=description,
    )
    try:
        with db.begin_nested():  # savepoint: a duplicate must not poison the outer transaction
            db.add(event)
            db.flush()
    except IntegrityError:
        return False
    profile = db.query(Profile).filter(Profile.user_id == user_id).with_for_update().one()
    profile.total_xp = (profile.total_xp or 0) + amount
    return True
