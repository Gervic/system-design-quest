"""XP, career and achievement rules. The backend is the only authority (see CLAUDE.md 7.3)."""
from datetime import datetime
from typing import Dict, List

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.models import (
    Achievement,
    ArchitectureProject,
    LessonProgress,
    SimulationRun,
    MissionProgress,
    Profile,
    UserAchievement,
    XPEvent,
)
from app.core.utils import generate_id
from app.modules.gamification import levels

XP_LESSON_COMPLETED = 20
XP_QUIZ_PASSED = 30


def grant_xp(
    db: Session, user_id: str, event_type: str, source_id: str, amount: int, description: str
) -> bool:
    """Grant XP once per (user, event_type, source_id).

    Returns True if XP was awarded, False if it had already been granted. Safe to retry and
    safe under concurrency: the unique constraint on xp_events is the final arbiter. The caller
    owns the outer transaction; the event, the balance and the career stage are written together.
    """
    event = XPEvent(
        id=generate_id(),
        user_id=user_id,
        event_type=event_type,
        source_id=source_id,
        xp_amount=amount,
        description=description,
    )
    try:
        with db.begin_nested():  # savepoint: a duplicate must not poison the outer transaction
            db.add(event)
            db.flush()
    except IntegrityError:
        return False
    profile = db.query(Profile).filter(Profile.user_id == user_id).with_for_update().one()
    profile.total_xp = (profile.total_xp or 0) + amount
    profile.current_career_level = levels.career_for(profile.total_xp)
    return True


# ---- Achievements ----
def _metrics(db: Session, user_id: str) -> Dict[str, int]:
    """Read-only counters used by achievement criteria."""
    return {
        "lessons_completed": db.query(func.count(LessonProgress.id))
        .filter_by(user_id=user_id, status="completed").scalar() or 0,
        "missions_completed": db.query(func.count(MissionProgress.id))
        .filter_by(user_id=user_id, status="completed").scalar() or 0,
        "architectures_created": db.query(func.count(ArchitectureProject.id)).filter_by(user_id=user_id).scalar() or 0,
        "simulations_run": db.query(func.count(SimulationRun.id))
        .join(ArchitectureProject, ArchitectureProject.id == SimulationRun.architecture_id)
        .filter(ArchitectureProject.user_id == user_id).scalar() or 0,
        "total_xp": db.query(Profile.total_xp).filter(Profile.user_id == user_id).scalar() or 0,
    }


def _criteria_met(criteria: dict, metrics: Dict[str, int]) -> bool:
    """Supported criteria: {"type": "lessons_completed"|"missions_completed"|"architectures_created"|"simulations_run", "count": n} and
    {"type": "total_xp", "min": n}. Unknown criteria (features not built yet) never unlock."""
    kind = criteria.get("type") if isinstance(criteria, dict) else None
    if kind in ("lessons_completed", "missions_completed", "architectures_created", "simulations_run"):
        return isinstance(criteria.get("count"), int) and metrics[kind] >= criteria["count"]
    if kind == "total_xp":
        return isinstance(criteria.get("min"), int) and metrics["total_xp"] >= criteria["min"]
    return False


def evaluate_achievements(db: Session, user_id: str) -> List[Achievement]:
    """Unlock every achievement whose criteria are now met. Idempotent; returns the new ones."""
    unlocked = {row[0] for row in db.query(UserAchievement.achievement_id).filter_by(user_id=user_id)}
    metrics = _metrics(db, user_id)
    new: List[Achievement] = []
    for achievement in db.query(Achievement).filter(Achievement.is_active.is_(True)):
        if achievement.id in unlocked or not _criteria_met(achievement.criteria or {}, metrics):
            continue
        try:
            with db.begin_nested():
                db.add(UserAchievement(id=generate_id(), user_id=user_id, achievement_id=achievement.id,
                                       unlocked_at=datetime.utcnow()))
                db.flush()
            new.append(achievement)
        except IntegrityError:  # unlocked concurrently
            pass
    return new


# ---- Reads ----
def career_summary(total_xp: int) -> dict:
    nxt = levels.next_career(total_xp)
    return {
        "career_level": levels.career_for(total_xp),
        "level": levels.level_for(total_xp),
        "xp_into_level": levels.xp_into_level(total_xp),
        "xp_per_level": levels.XP_PER_LEVEL,
        "next_career_level": nxt[0] if nxt else None,
        "xp_to_next_career_level": nxt[1] if nxt else None,
    }


def xp_history(db: Session, user_id: str, limit: int, offset: int) -> List[XPEvent]:
    return (
        db.query(XPEvent).filter_by(user_id=user_id)
        .order_by(XPEvent.created_at.desc(), XPEvent.id).offset(offset).limit(limit).all()
    )


def list_achievements(db: Session, user_id: str) -> List[dict]:
    unlocked = {
        a.achievement_id: a.unlocked_at for a in db.query(UserAchievement).filter_by(user_id=user_id)
    }
    rows = db.query(Achievement).filter(Achievement.is_active.is_(True)).order_by(Achievement.name).all()
    return [
        {"id": a.id, "code": a.code, "name": a.name, "description": a.description,
         "unlocked": a.id in unlocked, "unlocked_at": unlocked.get(a.id)}
        for a in rows
    ]
