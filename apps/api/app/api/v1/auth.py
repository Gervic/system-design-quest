from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.models import Profile, User
from app.core.schemas import MeResponse, RegisterRequest, Token, UserLogin
from app.core.security import create_access_token, hash_password, verify_password
from app.core.utils import generate_id
from app.database.session import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=MeResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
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
        raise HTTPException(status.HTTP_409_CONFLICT, "Email or username already in use")
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not verify_password(payload.password, user.password_hash if user else None) or not user.is_active:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=MeResponse)
def me(current_user: User = Depends(get_current_user)):
    return current_user
