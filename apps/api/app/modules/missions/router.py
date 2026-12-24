from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.models import User
from app.database.session import get_db
from app.modules.missions import schemas, service

router = APIRouter(tags=["missions"])


def _call(fn, *args):
    try:
        return fn(*args)
    except service.NotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    except service.NotAvailableError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Mission is not available yet")


@router.get("/missions", response_model=List[schemas.MissionOut])
def missions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.list_missions(db, user)


@router.get("/missions/{mission_id}", response_model=schemas.MissionOut)
def mission(mission_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.get_mission, db, user, mission_id)


@router.post("/missions/{mission_id}/complete", response_model=schemas.MissionCompleteOut)
def complete(mission_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.complete_mission, db, user, mission_id)
