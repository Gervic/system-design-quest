from typing import Optional

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.models import User
from app.core.security import decode_access_claims
from app.database.session import get_db

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized
    claims = decode_access_claims(credentials.credentials)
    if claims is None:
        raise unauthorized
    user_id, token_version = claims
    user = db.get(User, user_id)
    # A token issued before the last logout carries an older version and is rejected.
    if user is None or not user.is_active or (user.token_version or 0) != token_version:
        raise unauthorized
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Editorial/admin routes. The role comes from the database, never from the request."""
    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return user


_SUPPORTED_LANGUAGES = {"en": "en", "pt-br": "pt-BR", "pt": "pt-BR"}


def requested_language(accept_language: Optional[str] = Header(default=None)) -> Optional[str]:
    """The language the client is browsing in, from `Accept-Language` (the web app sends its locale there), or None
    when the header is missing or names nothing we support. Only the first tag is used; the value is mapped to a
    known code, never echoed."""
    if not accept_language:
        return None
    first = accept_language.split(",")[0].split(";")[0].strip().lower()
    return _SUPPORTED_LANGUAGES.get(first)
