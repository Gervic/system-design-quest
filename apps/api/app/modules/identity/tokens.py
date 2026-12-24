"""Single-use, expiring tokens for e-mail verification and password reset.

The raw token only exists in the e-mailed link; the database keeps its SHA-256 (a 256-bit random value does not
need a slow hash). Consuming is one atomic UPDATE, so two concurrent requests cannot both succeed."""
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.core.models import AuthToken
from app.core.utils import generate_id

VERIFY_EMAIL = "verify_email"
RESET_PASSWORD = "reset_password"


def _hash(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def issue(db: Session, user_id: str, purpose: str, ttl: timedelta) -> str:
    """Create a token (replacing the user's earlier unused tokens of the same purpose) and return the raw value."""
    now = datetime.utcnow()
    db.query(AuthToken).filter(
        AuthToken.user_id == user_id, AuthToken.purpose == purpose, AuthToken.used_at.is_(None)
    ).update({AuthToken.used_at: now}, synchronize_session=False)
    raw = secrets.token_urlsafe(32)
    db.add(AuthToken(id=generate_id(), user_id=user_id, purpose=purpose, token_hash=_hash(raw), expires_at=now + ttl, created_at=now))
    db.commit()
    return raw


def consume(db: Session, raw: str, purpose: str) -> Optional[str]:
    """Mark a valid token used and return its user id, or None when it is unknown, used, expired or of another purpose."""
    now = datetime.utcnow()
    row = db.query(AuthToken).filter(AuthToken.token_hash == _hash(raw), AuthToken.purpose == purpose).first()
    if row is None:
        return None
    claimed = (
        db.query(AuthToken)
        .filter(AuthToken.id == row.id, AuthToken.used_at.is_(None), AuthToken.expires_at > now)
        .update({AuthToken.used_at: now}, synchronize_session=False)
    )
    db.commit()
    return row.user_id if claimed == 1 else None


def revoke_all(db: Session, user_id: str, purpose: str) -> None:
    db.query(AuthToken).filter(
        AuthToken.user_id == user_id, AuthToken.purpose == purpose, AuthToken.used_at.is_(None)
    ).update({AuthToken.used_at: datetime.utcnow()}, synchronize_session=False)
    db.commit()
