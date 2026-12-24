from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import bearer_scheme, get_current_user
from app.core.config import settings
from app.core.models import Profile, User
from app.core.rate_limit import client_ip, limiter
from app.core import email_templates
from app.core.email_sender import Email, send_email_safely
from app.core.schemas import (
    ForgotPasswordRequest, MeResponse, RegisterAccepted, RegisterRequest, ResetPasswordRequest, Token, TokenSubmit,
    UserLogin,
)
from app.modules.identity import tokens
from app.core.security import create_access_token, decode_claims, hash_password, verify_password
from app.core.utils import generate_id
from app.database.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


def _mail(user: User, kind: str, token: str = "") -> Email:
    language = user.profile.language if user.profile and user.profile.language in ("en", "pt-BR") else "en"
    subject, body = email_templates.render(kind, language, email_templates.link(kind, language, token))
    return Email(to=user.email, subject=subject, body=body)


def _send_verification(db: Session, user: User, background: BackgroundTasks) -> None:
    raw = tokens.issue(db, user.id, tokens.VERIFY_EMAIL, timedelta(hours=settings.EMAIL_VERIFY_TTL_HOURS))
    background.add_task(send_email_safely, _mail(user, "verify_email", raw))


def _invalid_token() -> HTTPException:
    return HTTPException(status.HTTP_400_BAD_REQUEST, {"code": "invalid_token"})


def _limit_token_attempts(request: Request) -> None:
    key = f"token:ip:{client_ip(request)}"
    if limiter.count(key, settings.AUTH_WINDOW_SECONDS) >= settings.AUTH_TOKEN_ATTEMPTS_MAX_PER_IP:
        raise _too_many(key)
    limiter.hit(key, settings.AUTH_WINDOW_SECONDS)


def _too_many(key: str) -> HTTPException:
    return HTTPException(
        status.HTTP_429_TOO_MANY_REQUESTS,
        {"code": "rate_limited"},
        headers={"Retry-After": str(limiter.retry_after(key, settings.AUTH_WINDOW_SECONDS))},
    )


@router.post("/register", response_model=RegisterAccepted, status_code=status.HTTP_202_ACCEPTED)
def register(payload: RegisterRequest, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    ip_key = f"register:ip:{client_ip(request)}"
    if limiter.count(ip_key, settings.AUTH_WINDOW_SECONDS) >= settings.AUTH_REGISTER_MAX_PER_IP:
        raise _too_many(ip_key)
    limiter.hit(ip_key, settings.AUTH_WINDOW_SECONDS)
    email = payload.email.lower()
    # The answer must not reveal whether the e-mail is already registered: an existing address gets the same
    # response as a new one (and pays the same hashing cost). The client then signs in, which only works for
    # the real owner of the address.
    existing = db.query(User).filter(User.email == email).first()
    if existing:
        hash_password(payload.password)
        # Tell the real owner (and only them) that someone tried; at most one notice per address per window.
        notice_key = f"register-notice:{email}"
        if limiter.count(notice_key, settings.AUTH_WINDOW_SECONDS) == 0:
            limiter.hit(notice_key, settings.AUTH_WINDOW_SECONDS)
            background.add_task(send_email_safely, _mail(existing, "account_exists"))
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
    _send_verification(db, user, background)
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


@router.post("/refresh", response_model=Token)
def refresh(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    current_user: User = Depends(get_current_user),
):
    """Renew an active session: a new token with a fresh lifetime, same revocation version and same login time.
    Only a still-valid token can be renewed (an expired one means signing in again), and never beyond
    SESSION_MAX_AGE_HOURS since the original login."""
    claims = decode_claims(credentials.credentials)  # get_current_user already proved it is valid
    now = int(datetime.now(timezone.utc).timestamp())
    auth_time = claims.auth_time if claims and claims.auth_time is not None else now
    key = f"refresh:user:{current_user.id}"
    if limiter.count(key, settings.AUTH_WINDOW_SECONDS) >= settings.AUTH_REFRESH_MAX_PER_USER:
        raise _too_many(key)
    limiter.hit(key, settings.AUTH_WINDOW_SECONDS)
    if now - auth_time > settings.SESSION_MAX_AGE_HOURS * 3600:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, {"code": "session_expired"}, headers={"WWW-Authenticate": "Bearer"}
        )
    return Token(access_token=create_access_token(current_user.id, token_version=current_user.token_version or 0, auth_time=auth_time))


@router.get("/me", response_model=MeResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/verify-email", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def verify_email(payload: TokenSubmit, request: Request, db: Session = Depends(get_db)):
    """The token in the e-mailed link is the credential, so this route needs no session."""
    _limit_token_attempts(request)
    user_id = tokens.consume(db, payload.token, tokens.VERIFY_EMAIL)
    if user_id is None:
        raise _invalid_token()
    db.query(User).filter(User.id == user_id, User.email_verified_at.is_(None)).update({User.email_verified_at: datetime.utcnow()})
    db.commit()


@router.post("/resend-verification", response_model=RegisterAccepted, status_code=status.HTTP_202_ACCEPTED)
def resend_verification(background: BackgroundTasks, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.email_verified_at is not None:
        return RegisterAccepted()
    key = f"resend:user:{current_user.id}"
    if limiter.count(key, settings.AUTH_WINDOW_SECONDS) >= settings.AUTH_RESEND_MAX_PER_USER:
        raise _too_many(key)
    limiter.hit(key, settings.AUTH_WINDOW_SECONDS)
    _send_verification(db, current_user, background)
    return RegisterAccepted()


@router.post("/forgot-password", response_model=RegisterAccepted, status_code=status.HTTP_202_ACCEPTED)
def forgot_password(payload: ForgotPasswordRequest, request: Request, background: BackgroundTasks, db: Session = Depends(get_db)):
    """Always answers the same, whether or not the address has an account (no account enumeration)."""
    window = settings.AUTH_WINDOW_SECONDS
    ip_key = f"forgot:ip:{client_ip(request)}"
    if limiter.count(ip_key, window) >= settings.AUTH_FORGOT_MAX_PER_IP:
        raise _too_many(ip_key)
    limiter.hit(ip_key, window)
    email = payload.email.lower()
    email_key = f"forgot:email:{email}"
    user = db.query(User).filter(User.email == email).first()
    over_limit = limiter.count(email_key, window) >= settings.AUTH_FORGOT_MAX_PER_EMAIL
    limiter.hit(email_key, window)  # unknown addresses count too, so the limit says nothing about existence
    if user is not None and user.is_active and not over_limit:
        raw = tokens.issue(db, user.id, tokens.RESET_PASSWORD, timedelta(minutes=settings.PASSWORD_RESET_TTL_MINUTES))
        background.add_task(send_email_safely, _mail(user, "reset_password", raw))
    return RegisterAccepted()


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def reset_password(payload: ResetPasswordRequest, request: Request, db: Session = Depends(get_db)):
    _limit_token_attempts(request)
    user_id = tokens.consume(db, payload.token, tokens.RESET_PASSWORD)
    user = db.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise _invalid_token()
    user.password_hash = hash_password(payload.new_password)
    user.token_version = (user.token_version or 0) + 1  # every existing session ends
    if user.email_verified_at is None:  # the link reached the mailbox, so the address is proven
        user.email_verified_at = datetime.utcnow()
    db.commit()
    tokens.revoke_all(db, user.id, tokens.RESET_PASSWORD)
    limiter.reset(f"login:email:{user.email}")  # a reset also clears the login lock-out for that address
