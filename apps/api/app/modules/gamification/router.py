from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.models import User
from app.database.session import get_db
from app.modules.gamification import service

router = APIRouter(tags=["gamification"])


class XPEventOut(BaseModel):
    id: str
    event_type: str
    xp_amount: int
    description: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class AchievementOut(BaseModel):
    id: str
    code: Optional[str]
    name: str
    description: Optional[str]
    unlocked: bool
    unlocked_at: Optional[datetime]


@router.get("/profile/xp-history", response_model=List[XPEventOut])
def xp_history(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return service.xp_history(db, user.id, limit, offset)


@router.get("/profile/achievements", response_model=List[AchievementOut])
def achievements(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.list_achievements(db, user.id)
