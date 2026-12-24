from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

ALGORITHM = "HS256"
_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# Used to equalize timing when the user does not exist.
_DUMMY_HASH = _pwd_context.hash("dummy-password-for-timing")


def hash_password(password: str) -> str:
    return _pwd_context.hash(password)


def verify_password(password: str, password_hash: Optional[str]) -> bool:
    if password_hash is None:
        _pwd_context.verify(password, _DUMMY_HASH)
        return False
    return _pwd_context.verify(password, password_hash)


def create_access_token(
    subject: str, expires_minutes: Optional[int] = None, token_version: int = 0, auth_time: Optional[int] = None
) -> str:
    """`auth_time` (epoch seconds) is when the user really logged in; a refreshed token keeps it, so a session
    cannot be extended past SESSION_MAX_AGE_HOURS."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    claims = {"sub": subject, "exp": expire, "tv": token_version, "at": auth_time if auth_time is not None else int(now.timestamp())}
    return jwt.encode(claims, settings.SECRET_KEY, algorithm=ALGORITHM)


@dataclass(frozen=True)
class TokenClaims:
    subject: str
    version: int  # compared with users.token_version (revocation)
    auth_time: Optional[int]  # epoch seconds of the original login; None for tokens issued before it existed


def decode_claims(token: str) -> Optional[TokenClaims]:
    """The claims of a valid, unexpired token, or None."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None
    sub, tv, at = payload.get("sub"), payload.get("tv", 0), payload.get("at")
    if not isinstance(sub, str) or not isinstance(tv, int) or isinstance(tv, bool):
        return None
    if at is not None and (not isinstance(at, int) or isinstance(at, bool)):
        return None
    return TokenClaims(sub, tv, at)


def decode_access_claims(token: str) -> Optional[Tuple[str, int]]:
    """Return (user id, token version) or None if the token is invalid/expired. A token without a version
    claim counts as version 0."""
    claims = decode_claims(token)
    return (claims.subject, claims.version) if claims else None


def decode_access_token(token: str) -> Optional[str]:
    """Return the subject (user id) or None if the token is invalid/expired."""
    claims = decode_access_claims(token)
    return claims[0] if claims else None
