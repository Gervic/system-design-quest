from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.models import User
from app.database.session import get_db
from app.modules.simulation import domain, schemas, service

router = APIRouter(tags=["simulation"])


def _call(fn, *args):
    try:
        return fn(*args)
    except service.NotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    except domain.SimulationInputError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, {"code": exc.code})
    except service.StoredDataError:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Architecture data is temporarily unavailable")


@router.get("/scenarios", response_model=List[schemas.ScenarioOut])
def scenarios(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.list_scenarios(db)


@router.post("/simulations/run", response_model=schemas.RunOut, status_code=status.HTTP_201_CREATED)
def run(payload: schemas.RunRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.run_simulation, db, user, payload)


@router.get("/simulations", response_model=List[schemas.RunSummary])
def runs(
    architecture_id: str = Query(max_length=36),
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _call(service.list_runs, db, user, architecture_id, limit, offset)


@router.get("/simulations/{run_id}", response_model=schemas.RunOut)
def get_run(run_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _call(service.get_run, db, user, run_id)
