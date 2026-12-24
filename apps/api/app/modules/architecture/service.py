import logging
from datetime import datetime
from typing import List, Optional, Tuple

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.models import ArchitectureProject, ArchitectureVersion, Mission, User
from app.core.utils import generate_id
from app.modules.architecture import mission_rules, schemas
from app.modules.architecture.catalog import COMPONENTS
from app.modules.architecture.graph import EMPTY_GRAPH, ArchitectureGraph
from app.modules.architecture.validation import Issue, has_errors, validate_graph
from app.modules.gamification.service import evaluate_achievements

logger = logging.getLogger(__name__)

MAX_PROJECTS_PER_USER = 20


class NotFoundError(Exception):
    pass


class InvalidArchitectureError(Exception):
    def __init__(self, issues: List[Issue]):
        self.issues = issues


class InvalidMissionError(Exception):
    pass


class LimitReachedError(Exception):
    pass


class ConflictError(Exception):
    pass


class StoredDataError(Exception):
    """Persisted graph no longer satisfies the contract."""


def list_components() -> List[schemas.ComponentOut]:
    return [
        schemas.ComponentOut(
            type=c.type, category=c.category, simulated=c.simulated, connects_to=sorted(c.connects_to),
            config=[
                schemas.ConfigFieldOut(name=f.name, kind=f.kind, unit=f.unit, default=f.default,
                                       minimum=f.minimum, maximum=f.maximum, choices=list(f.choices))
                for f in c.config
            ],
        )
        for c in COMPONENTS.values()
    ]


def _issue_out(i: Issue) -> schemas.IssueOut:
    return schemas.IssueOut(code=i.code, severity=i.severity, node_id=i.node_id, edge_id=i.edge_id, params=i.params)


def _mission_slug(db: Session, mission_id: Optional[str]) -> Optional[str]:
    if mission_id is None:
        return None
    mission = db.get(Mission, mission_id)
    if mission is None or not mission.is_active:
        raise InvalidMissionError
    return mission.slug


def _analyze(graph: ArchitectureGraph, mission_slug: Optional[str]) -> Tuple[List[Issue], List[dict]]:
    return validate_graph(graph), (mission_rules.check_mission(graph, mission_slug) if mission_slug else [])


def validate(db: Session, payload: schemas.ValidateRequest) -> schemas.ValidationOut:
    issues, checks = _analyze(payload.architecture, _mission_slug(db, payload.mission_id))
    return schemas.ValidationOut(
        valid=not has_errors(issues), issues=[_issue_out(i) for i in issues],
        mission_checks=[schemas.MissionCheckOut(**c) for c in checks],
    )


def _latest(db: Session, project_id: str) -> Optional[ArchitectureVersion]:
    return (
        db.query(ArchitectureVersion).filter_by(project_id=project_id)
        .order_by(ArchitectureVersion.version_number.desc()).first()
    )


def _owned(db: Session, user: User, project_id: str) -> ArchitectureProject:
    """Other users' projects are indistinguishable from missing ones (no existence leak)."""
    project = db.get(ArchitectureProject, project_id)
    if project is None or project.user_id != user.id:
        raise NotFoundError
    return project


def _summary(project: ArchitectureProject, version: ArchitectureVersion) -> dict:
    return dict(
        id=project.id, title=project.title, description=project.description, mission_id=project.mission_id,
        version_number=version.version_number, updated_at=project.updated_at or project.created_at,
    )


def _project_out(db: Session, project: ArchitectureProject, version: ArchitectureVersion) -> schemas.ProjectOut:
    try:
        graph = ArchitectureGraph.model_validate(version.architecture)  # stored JSON is untrusted
    except ValidationError:
        logger.error("Invalid stored architecture for project %s version %s", project.id, version.id)
        raise StoredDataError
    slug = _mission_slug_or_none(db, project.mission_id)
    issues, checks = _analyze(graph, slug)
    return schemas.ProjectOut(
        **_summary(project, version), created_at=project.created_at, architecture=graph,
        issues=[_issue_out(i) for i in issues], mission_checks=[schemas.MissionCheckOut(**c) for c in checks],
    )


def _mission_slug_or_none(db: Session, mission_id: Optional[str]) -> Optional[str]:
    mission = db.get(Mission, mission_id) if mission_id else None
    return mission.slug if mission else None


def _require_valid(graph: ArchitectureGraph) -> None:
    issues = validate_graph(graph)
    if has_errors(issues):
        raise InvalidArchitectureError(issues)


def create_project(db: Session, user: User, payload: schemas.ProjectCreate) -> schemas.ProjectOut:
    if db.query(ArchitectureProject).filter_by(user_id=user.id).count() >= MAX_PROJECTS_PER_USER:
        raise LimitReachedError
    _mission_slug(db, payload.mission_id)
    graph = payload.architecture or ArchitectureGraph.model_validate(EMPTY_GRAPH)
    _require_valid(graph)
    now = datetime.utcnow()
    project = ArchitectureProject(
        id=generate_id(), user_id=user.id, mission_id=payload.mission_id, title=payload.title,
        description=payload.description, created_at=now, updated_at=now,
    )
    version = ArchitectureVersion(
        id=generate_id(), project_id=project.id, version_number=1, architecture=graph.model_dump(), created_at=now,
    )
    db.add_all([project, version])
    db.flush()
    evaluate_achievements(db, user.id)
    db.commit()
    return _project_out(db, project, version)


def list_projects(db: Session, user: User, limit: int, offset: int) -> List[schemas.ProjectSummary]:
    projects = (
        db.query(ArchitectureProject).filter_by(user_id=user.id)
        .order_by(ArchitectureProject.updated_at.desc(), ArchitectureProject.id).offset(offset).limit(limit).all()
    )
    out = []
    for p in projects:
        version = _latest(db, p.id)
        if version is not None:
            out.append(schemas.ProjectSummary(**_summary(p, version)))
    return out


def get_project(db: Session, user: User, project_id: str) -> schemas.ProjectOut:
    project = _owned(db, user, project_id)
    return _project_out(db, project, _latest(db, project.id))


def save_project(db: Session, user: User, project_id: str, payload: schemas.ProjectUpdate) -> schemas.ProjectOut:
    project = _owned(db, user, project_id)
    _require_valid(payload.architecture)
    if payload.title is not None:
        project.title = payload.title
    if payload.description is not None:
        project.description = payload.description
    new_doc = payload.architecture.model_dump()

    for _ in range(2):  # one retry if a concurrent save took our version number
        latest = _latest(db, project.id)
        if latest is not None and latest.architecture == new_doc:
            version = latest  # identical to the current version: do not pile up duplicates
            break
        version = ArchitectureVersion(
            id=generate_id(), project_id=project.id, version_number=(latest.version_number if latest else 0) + 1,
            architecture=new_doc, created_at=datetime.utcnow(),
        )
        try:
            with db.begin_nested():
                db.add(version)
                db.flush()
            break
        except IntegrityError:
            continue
    else:
        db.rollback()
        raise ConflictError
    project.updated_at = datetime.utcnow()
    db.commit()
    return _project_out(db, project, version)


def delete_project(db: Session, user: User, project_id: str) -> None:
    db.delete(_owned(db, user, project_id))
    db.commit()


def satisfied_mission_slugs(db: Session, user_id: str) -> set:
    """Public helper for the missions module: slugs of missions whose architecture rules are met
    by at least one of the user's projects (latest version, structurally valid)."""
    satisfied = set()
    for project in db.query(ArchitectureProject).filter_by(user_id=user_id):
        version = _latest(db, project.id)
        if version is None:
            continue
        try:
            graph = ArchitectureGraph.model_validate(version.architecture)
        except ValidationError:
            continue
        if has_errors(validate_graph(graph)):
            continue
        for slug in mission_rules.MISSION_RULES:
            checks = mission_rules.check_mission(graph, slug)
            if checks and all(c["met"] for c in checks):
                satisfied.add(slug)
    return satisfied


def load_graph_for_user(db: Session, user: User, project_id: str):
    """Public helper for other modules (e.g. simulation): the user's project, its latest version
    and the validated graph. Other users' projects look like missing ones."""
    project = _owned(db, user, project_id)
    version = _latest(db, project.id)
    if version is None:
        raise NotFoundError
    try:
        graph = ArchitectureGraph.model_validate(version.architecture)
    except ValidationError:
        raise StoredDataError
    if has_errors(validate_graph(graph)):
        raise StoredDataError
    return project, version, graph
