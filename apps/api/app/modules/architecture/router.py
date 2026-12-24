from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.models import User
from app.database.session import get_db
from app.modules.architecture import schemas, service

router = APIRouter(tags=["architecture"])


def _call(fn, *args):
    try:
        return fn(*args)
    except service.NotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    except service.InvalidArchitectureError as exc:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            {"code": "invalid_architecture", "issues": [service._issue_out(i).model_dump() for i in exc.issues]},
        )
    except service.InvalidMissionError:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, {"code": "invalid_mission"})
    except service.LimitReachedError:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "project_limit_reached"})
    except service.ConflictError:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "concurrent_update"})
    except service.StoredDataError:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Architecture data is temporarily unavailable")


@router.get("/components", response_model=List[schemas.ComponentOut])
def components(user: User = Depends(get_current_user)):
    return service.list_components()


@router.post("/architectures/validate", response_model=schemas.ValidationOut)
def validate(payload: schemas.ValidateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.validate, db, payload)


@router.post("/architectures", response_model=schemas.ProjectOut, status_code=status.HTTP_201_CREATED)
def create(payload: schemas.ProjectCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.create_project, db, user, payload)


@router.get("/architectures", response_model=List[schemas.ProjectSummary])
def list_(
    limit: int = Query(20, ge=1, le=50), offset: int = Query(0, ge=0),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    return service.list_projects(db, user, limit, offset)


@router.get("/architectures/{project_id}", response_model=schemas.ProjectOut)
def get(project_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.get_project, db, user, project_id)


@router.put("/architectures/{project_id}", response_model=schemas.ProjectOut)
def save(
    project_id: str, payload: schemas.ProjectUpdate,
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    return _call(service.save_project, db, user, project_id, payload)


@router.delete("/architectures/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(project_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    _call(service.delete_project, db, user, project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
