from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, requested_language
from app.core.models import User
from app.database.session import get_db
from app.modules.learning import schemas, service

router = APIRouter(tags=["learning"])


def _map_errors(fn, *args):
    try:
        return fn(*args)
    except service.NotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    except service.InvalidAnswersError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
    except service.ContentUnavailableError:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Lesson content is temporarily unavailable")


@router.get("/tracks", response_model=List[schemas.TrackOut])
def tracks(db: Session = Depends(get_db), user: User = Depends(get_current_user), language: Optional[str] = Depends(requested_language)):
    return service.list_tracks(db, user, language)


@router.get("/lessons/{lesson_id}", response_model=schemas.LessonOut)
def lesson(lesson_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user), language: Optional[str] = Depends(requested_language)):
    return _map_errors(service.get_lesson, db, user, lesson_id, language)


@router.post("/lessons/{lesson_id}/complete", response_model=schemas.LessonCompleteOut)
def complete_lesson(lesson_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _map_errors(service.complete_lesson, db, user, lesson_id)


@router.get("/quizzes/{quiz_id}", response_model=schemas.QuizOut)
def quiz(quiz_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _map_errors(service.get_quiz, db, user, quiz_id)


@router.post("/quizzes/{quiz_id}/attempts", response_model=schemas.AttemptOut)
def attempt(
    quiz_id: str,
    payload: schemas.AttemptIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _map_errors(service.submit_attempt, db, user, quiz_id, payload)


@router.get("/profile/progress", response_model=schemas.ProgressOut)
def progress(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.get_progress(db, user)
