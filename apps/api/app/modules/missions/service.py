from datetime import datetime
from typing import List, Optional, Set

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.models import Mission, MissionProgress, Profile, User
from app.core.utils import generate_id
from app.modules.gamification import service as gamification
from app.modules.architecture import service as architecture
from app.modules.learning import service as learning
from app.modules.simulation import service as simulation
from app.modules.missions import schemas

# Requirement types. Unlock types gate access; completion types define what must be done.
UNLOCK_TYPES = {"prerequisite_mission", "min_xp"}
COMPLETION_TYPES = {"complete_lesson", "build_architecture", "simulation_passed"}


class NotFoundError(Exception):
    pass


class NotAvailableError(Exception):
    """Mission is locked or has no playable content yet."""


class _Context:
    """Per-user facts needed to evaluate requirements, loaded once per request."""

    def __init__(self, db: Session, user: User):
        self.completed_missions: Set[str] = {
            m.slug
            for m in db.query(Mission)
            .join(MissionProgress, MissionProgress.mission_id == Mission.id)
            .filter(MissionProgress.user_id == user.id, MissionProgress.status == "completed")
        }
        self.completed_lessons: Set[str] = learning.completed_lesson_slugs(db, user.id)
        self.built_architectures: Set[str] = architecture.satisfied_mission_slugs(db, user.id)
        self.passed_simulations: Set[str] = simulation.passed_mission_slugs(db, user.id)
        self.total_xp: int = user.profile.total_xp or 0 if user.profile else 0


def _met(req_type: str, value: str, ctx: _Context) -> bool:
    if req_type == "prerequisite_mission":
        return value in ctx.completed_missions
    if req_type == "min_xp":
        return value.isdigit() and ctx.total_xp >= int(value)
    if req_type == "complete_lesson":
        return value in ctx.completed_lessons
    if req_type == "build_architecture":
        return value in ctx.built_architectures
    if req_type == "simulation_passed":
        return value in ctx.passed_simulations
    return False  # unknown requirement types are never satisfied


def _to_out(mission: Mission, ctx: _Context) -> schemas.MissionOut:
    reqs = [
        schemas.RequirementOut(
            kind="unlock" if r.type in UNLOCK_TYPES else "completion",
            type=r.type, value=r.value, met=_met(r.type, r.value, ctx),
        )
        for r in mission.requirements
    ]
    unlock = [r for r in reqs if r.kind == "unlock"]
    completion = [r for r in reqs if r.kind == "completion"]
    if mission.slug in ctx.completed_missions:
        status = "completed"
    elif not completion:
        status = "coming_soon"  # no playable content yet: never completable for free
    elif not all(r.met for r in unlock):
        status = "locked"
    else:
        status = "available"
    return schemas.MissionOut(
        id=mission.id, slug=mission.slug, title=mission.title, description=mission.description,
        order=mission.order or 0, xp_reward=mission.xp_reward or 0, status=status,
        scenario=simulation.MISSION_SCENARIOS.get(mission.slug), requirements=reqs,
    )


def _active_missions(db: Session) -> List[Mission]:
    return db.query(Mission).filter(Mission.is_active.is_(True)).order_by(Mission.order).all()


def list_missions(db: Session, user: User) -> List[schemas.MissionOut]:
    ctx = _Context(db, user)
    return [_to_out(m, ctx) for m in _active_missions(db)]


def _get(db: Session, mission_id: str) -> Mission:
    mission = db.get(Mission, mission_id)
    if mission is None or not mission.is_active:
        raise NotFoundError
    return mission


def get_mission(db: Session, user: User, mission_id: str) -> schemas.MissionOut:
    return _to_out(_get(db, mission_id), _Context(db, user))


def complete_mission(db: Session, user: User, mission_id: str) -> schemas.MissionCompleteOut:
    mission = _get(db, mission_id)
    state = _to_out(mission, _Context(db, user))
    if state.status == "completed":
        total = db.query(Profile.total_xp).filter(Profile.user_id == user.id).scalar() or 0
        return schemas.MissionCompleteOut(status="completed", xp_awarded=0, total_xp=total, new_achievements=[])
    if state.status != "available" or not all(r.met for r in state.requirements):
        raise NotAvailableError

    try:
        with db.begin_nested():
            db.add(MissionProgress(
                id=generate_id(), user_id=user.id, mission_id=mission.id, status="completed",
                started_at=datetime.utcnow(), completed_at=datetime.utcnow(), attempts=1,
            ))
            db.flush()
    except IntegrityError:  # completed concurrently by another request
        db.rollback()
        return complete_mission(db, user, mission_id)
    awarded = gamification.grant_xp(
        db, user.id, "mission_completed", mission.id, mission.xp_reward or 0, f"Completed mission {mission.slug}"
    )
    new = gamification.evaluate_achievements(db, user.id)
    db.commit()
    total = db.query(Profile.total_xp).filter(Profile.user_id == user.id).scalar() or 0
    return schemas.MissionCompleteOut(
        status="completed", xp_awarded=(mission.xp_reward or 0) if awarded else 0, total_xp=total,
        new_achievements=[a.code or a.name for a in new],
    )
