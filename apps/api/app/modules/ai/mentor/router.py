from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.models import User
from app.database.session import get_db
from app.modules.ai.mentor import schemas, service

router = APIRouter(prefix="/mentor", tags=["mentor"])


def _call(fn, *args):
    try:
        return fn(*args)
    except service.NotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    except service.RateLimitedError:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, {"code": "rate_limited"})
    except service.SessionFullError:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "session_full"})


@router.post("/messages", response_model=schemas.MessageOut)
def send(payload: schemas.MessageIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.send_message, db, user, payload)


@router.get("/sessions/{session_id}", response_model=schemas.SessionOut)
def session(session_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.get_session, db, user, session_id)


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(session_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _call(service.delete_session, db, user, session_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
