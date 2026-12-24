from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.models import Profile, User
from app.core.rate_limit import client_ip, limiter
from app.core.schemas import MeResponse, RegisterAccepted, RegisterRequest, Token, UserLogin
from app.core.security import create_access_token, hash_password, verify_password
from app.core.utils import generate_id
from app.database.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


def _too_many(key: str) -> HTTPException:
    return HTTPException(
        status.HTTP_429_TOO_MANY_REQUESTS,
        {"code": "rate_limited"},
        headers={"Retry-After": str(limiter.retry_after(key, settings.AUTH_WINDOW_SECONDS))},
    )


@router.post("/register", response_model=RegisterAccepted, status_code=status.HTTP_202_ACCEPTED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    ip_key = f"register:ip:{client_ip(request)}"
    if limiter.count(ip_key, settings.AUTH_WINDOW_SECONDS) >= settings.AUTH_REGISTER_MAX_PER_IP:
        raise _too_many(ip_key)
    limiter.hit(ip_key, settings.AUTH_WINDOW_SECONDS)
    email = payload.email.lower()
    # The answer must not reveal whether the e-mail is already registered: an existing address gets the same
    # response as a new one (and pays the same hashing cost). The client then signs in, which only works for
    # the real owner of the address.
    if db.query(User).filter(User.email == email).first():
        hash_password(payload.password)
        return RegisterAccepted()
    if db.query(Profile).filter(Profile.username == payload.username).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Username already taken")

    user = User(id=generate_id(), email=email, password_hash=hash_password(payload.password))
    user.profile = Profile(
        id=generate_id(),
        username=payload.username,
        display_name=payload.display_name or payload.username,
        language=payload.language,
        initial_knowledge_level=payload.initial_knowledge_level,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # race on unique email/username
        db.rollback()
        if db.query(User).filter(User.email == email).first():
            return RegisterAccepted()
        raise HTTPException(status.HTTP_409_CONFLICT, "Username already taken")
    return RegisterAccepted()


@router.post("/login", response_model=Token)
def login(payload: UserLogin, request: Request, db: Session = Depends(get_db)):
    window = settings.AUTH_WINDOW_SECONDS
    email = payload.email.lower()
    ip_key, email_key = f"login:ip:{client_ip(request)}", f"login:email:{email}"
    # Checked before the password so a blocked caller learns nothing and costs no bcrypt work.
    if limiter.count(ip_key, window) >= settings.AUTH_LOGIN_MAX_ATTEMPTS_PER_IP:
        raise _too_many(ip_key)
    if limiter.count(email_key, window) >= settings.AUTH_LOGIN_MAX_FAILURES_PER_EMAIL:
        raise _too_many(email_key)
    limiter.hit(ip_key, window)
    user = db.query(User).filter(User.email == email).first()
    if not verify_password(payload.password, user.password_hash if user else None) or not user.is_active:
        limiter.hit(email_key, window)
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    limiter.reset(email_key)
    return Token(access_token=create_access_token(user.id, token_version=user.token_version or 0))


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Revoke every token issued to this user so far (the next login gets a new version). It signs the user
    out of all devices; a stolen token stops working immediately instead of at expiry."""
    db.query(User).filter(User.id == current_user.id).update({User.token_version: User.token_version + 1})
    db.commit()


@router.get("/me", response_model=MeResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user
