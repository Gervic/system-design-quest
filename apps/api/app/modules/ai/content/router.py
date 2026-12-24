from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.models import User
from app.database.session import get_db
from app.modules.ai.content import api_schemas, service
from app.modules.ai.content.schemas import GenerationInput

router = APIRouter(prefix="/admin/content", tags=["admin-content"])

_STATUSES = "^(ready_for_review|invalid|failed|approved|rejected|published)$"


def _call(fn, *args):
    try:
        return fn(*args)
    except service.NotFoundError:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    except service.RateLimitedError:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, {"code": "rate_limited"})
    except service.WorkflowError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": exc.code})


@router.post("/generate", response_model=api_schemas.DraftOut, status_code=status.HTTP_201_CREATED)
def generate(payload: GenerationInput, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """Always records a draft. Provider failures yield `status: failed` with an `error_code`; the draft is never published."""
    return _call(service.generate_draft, db, admin, payload)


@router.get("/drafts", response_model=List[api_schemas.DraftSummary])
def drafts(
    status_filter: Optional[str] = Query(default=None, alias="status", pattern=_STATUSES),
    limit: int = Query(20, ge=1, le=50), offset: int = Query(0, ge=0),
    db: Session = Depends(get_db), admin: User = Depends(require_admin),
):
    return _call(service.list_drafts, db, admin, status_filter, limit, offset)


@router.get("/drafts/{draft_id}", response_model=api_schemas.DraftOut)
def draft(draft_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return _call(service.get_draft, db, admin, draft_id)


@router.put("/drafts/{draft_id}", response_model=api_schemas.DraftOut)
def update(draft_id: str, payload: api_schemas.UpdateDraft, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return _call(service.update_draft, db, admin, draft_id, payload.content)


@router.post("/drafts/{draft_id}/approve", response_model=api_schemas.DraftOut)
def approve(draft_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return _call(service.approve_draft, db, admin, draft_id)


@router.post("/drafts/{draft_id}/reject", response_model=api_schemas.DraftOut)
def reject(draft_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return _call(service.reject_draft, db, admin, draft_id)


@router.post("/drafts/{draft_id}/publish", response_model=api_schemas.PublishOut)
def publish(draft_id: str, payload: api_schemas.PublishRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return _call(service.publish_draft, db, admin, draft_id, payload)
