import time
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.models import ArchitectureProject, ArchitectureVersion, Scenario, SimulationRun, User
from app.core.utils import generate_id
from app.modules.architecture import service as architecture
from app.modules.gamification.service import evaluate_achievements
from app.modules.simulation import domain as d
from app.modules.simulation import schemas
from app.modules.simulation.engine import input_hash, normalize_architecture, resolve_failures, simulate
from app.modules.simulation.scenarios import SCENARIOS, ScenarioParams

MAX_RUNS_PER_PROJECT = 50


class NotFoundError(Exception):
    pass


class StoredDataError(Exception):
    pass


def sync_scenarios(db: Session) -> None:
    """Mirror the version-controlled scenario definitions into the database (idempotent)."""
    rows = {s.slug: s for s in db.query(Scenario).filter(Scenario.slug.isnot(None))}
    for definition in SCENARIOS:
        row = rows.get(definition["slug"])
        if row is None:
            db.add(Scenario(id=generate_id(), slug=definition["slug"], version=definition["version"],
                            name=definition["name"], description=definition["description"],
                            parameters=definition["parameters"]))
        elif (row.version or 0) < definition["version"]:
            row.version, row.name, row.description = definition["version"], definition["name"], definition["description"]
            row.parameters = definition["parameters"]
    db.commit()


def _scenario_out(s: Scenario) -> schemas.ScenarioOut:
    params = ScenarioParams.model_validate(s.parameters)
    return schemas.ScenarioOut(
        id=s.id, slug=s.slug, version=s.version, name=s.name, description=s.description,
        requests_per_second=params.requests_per_second, failure_count=sum(f.count for f in params.failures),
    )


def list_scenarios(db: Session) -> List[schemas.ScenarioOut]:
    rows = db.query(Scenario).filter(Scenario.slug.isnot(None)).order_by(Scenario.name).all()
    order = {s["slug"]: i for i, s in enumerate(SCENARIOS)}
    return [_scenario_out(s) for s in sorted(rows, key=lambda r: order.get(r.slug, 99))]


def _summary(run: SimulationRun, version_number: Optional[int]) -> dict:
    data = run.results
    return dict(
        id=run.id, architecture_id=run.architecture_id, architecture_version_number=version_number,
        scenario=data["scenario"], outcome=data["result"]["outcome"],
        success_rate=data["result"]["metrics"]["success_rate"], created_at=run.created_at,
    )


def run_simulation(db: Session, user: User, payload: schemas.RunRequest) -> schemas.RunOut:
    project, version, graph = _load(db, user, payload.architecture_id)
    scenario_row = db.query(Scenario).filter_by(slug=payload.scenario_slug).first()
    if scenario_row is None:
        raise NotFoundError
    params = ScenarioParams.model_validate(scenario_row.parameters)

    arch = normalize_architecture(graph)
    failed = resolve_failures(arch, [f.model_dump() for f in params.failures])
    rps = payload.requests_per_second or params.requests_per_second
    scenario_input = {
        "slug": scenario_row.slug, "version": scenario_row.version, "requests_per_second": rps,
        "failed_components": failed,
    }
    started = time.perf_counter()
    result = simulate(arch, {"requests_per_second": rps}, failed)  # may raise SimulationInputError
    elapsed_ms = int((time.perf_counter() - started) * 1000)

    digest = input_hash(arch, scenario_input)
    run = SimulationRun(
        id=generate_id(), architecture_id=project.id, architecture_version_id=version.id, scenario_id=scenario_row.id,
        simulation_engine_version=d.ENGINE_VERSION, input_hash=digest, execution_time_ms=elapsed_ms,
        created_at=datetime.utcnow(),
        # Everything needed to reproduce the run: the normalized input, not a reference to mutable rows.
        results={"scenario": scenario_input, "architecture": arch, "result": result},
    )
    db.add(run)
    db.flush()
    _prune(db, project.id)
    evaluate_achievements(db, user.id)
    db.commit()
    return _run_out(run, version.version_number)


def _prune(db: Session, project_id: str) -> None:
    """Keep the newest MAX_RUNS_PER_PROJECT runs so history cannot grow without bound."""
    keep = (
        db.query(SimulationRun.id).filter_by(architecture_id=project_id)
        .order_by(SimulationRun.created_at.desc(), SimulationRun.id).limit(MAX_RUNS_PER_PROJECT).subquery()
    )
    db.query(SimulationRun).filter(SimulationRun.architecture_id == project_id, ~SimulationRun.id.in_(db.query(keep.c.id))).delete(
        synchronize_session=False
    )


def _load(db: Session, user: User, project_id: str):
    try:
        return architecture.load_graph_for_user(db, user, project_id)
    except architecture.NotFoundError:
        raise NotFoundError
    except architecture.StoredDataError:
        raise StoredDataError


def _run_out(run: SimulationRun, version_number: Optional[int]) -> schemas.RunOut:
    return schemas.RunOut(
        **_summary(run, version_number), engine_version=run.simulation_engine_version, input_hash=run.input_hash or "",
        execution_time_ms=run.execution_time_ms or 0, result=run.results["result"],
    )


def _owned_run(db: Session, user: User, run_id: str) -> SimulationRun:
    run = db.get(SimulationRun, run_id)
    project = db.get(ArchitectureProject, run.architecture_id) if run else None
    if run is None or project is None or project.user_id != user.id:
        raise NotFoundError  # other users' runs look missing
    return run


def _version_number(db: Session, run: SimulationRun) -> Optional[int]:
    v = db.get(ArchitectureVersion, run.architecture_version_id) if run.architecture_version_id else None
    return v.version_number if v else None


def get_run(db: Session, user: User, run_id: str) -> schemas.RunOut:
    run = _owned_run(db, user, run_id)
    return _run_out(run, _version_number(db, run))


def list_runs(db: Session, user: User, architecture_id: str, limit: int, offset: int) -> List[schemas.RunSummary]:
    project = db.get(ArchitectureProject, architecture_id)
    if project is None or project.user_id != user.id:
        raise NotFoundError
    runs = (
        db.query(SimulationRun).filter_by(architecture_id=architecture_id)
        .order_by(SimulationRun.created_at.desc(), SimulationRun.id).offset(offset).limit(limit).all()
    )
    return [schemas.RunSummary(**_summary(r, _version_number(db, r))) for r in runs]


# The scenario a design must handle to "pass" each mission (at no less than the scenario's default load).
MISSION_SCENARIOS = {
    "build-first-app": "steady-traffic",
    "handle-traffic": "growing-traffic",
    "make-it-faster": "popular-pages",
    "never-go-down": "peak-server-failure",
}


def passed_mission_slugs(db: Session, user_id: str) -> set:
    """Public helper for the missions module: slugs of missions for which the user has a run that
    (1) used the mission's scenario at its full default load, (2) ended healthy, and (3) was made
    on an architecture version that satisfies the mission's architecture rules."""
    from app.modules.architecture import mission_rules
    from app.modules.architecture.graph import ArchitectureGraph
    from pydantic import ValidationError

    scenarios = {s.slug: s for s in db.query(Scenario).filter(Scenario.slug.in_(set(MISSION_SCENARIOS.values())))}
    by_id = {s.id: slug for slug, s in scenarios.items()}
    if not by_id:
        return set()
    minimum = {slug: ScenarioParams.model_validate(s.parameters).requests_per_second for slug, s in scenarios.items()}
    runs = (
        db.query(SimulationRun)
        .join(ArchitectureProject, ArchitectureProject.id == SimulationRun.architecture_id)
        .filter(ArchitectureProject.user_id == user_id, SimulationRun.scenario_id.in_(list(by_id)))
        .all()
    )
    passed = set()
    checked = {}  # architecture version id -> missions whose architecture rules it satisfies
    for run in runs:
        data = run.results or {}
        if data.get("result", {}).get("outcome") != "healthy":
            continue
        scenario_slug = by_id[run.scenario_id]
        if data.get("scenario", {}).get("requests_per_second", 0) < minimum[scenario_slug]:
            continue
        vid = run.architecture_version_id
        if vid not in checked:
            version = db.get(ArchitectureVersion, vid) if vid else None
            satisfied = set()
            if version is not None:
                try:
                    graph = ArchitectureGraph.model_validate(version.architecture)
                    for slug in mission_rules.MISSION_RULES:
                        checks = mission_rules.check_mission(graph, slug)
                        if checks and all(c["met"] for c in checks):
                            satisfied.add(slug)
                except ValidationError:
                    pass
            checked[vid] = satisfied
        passed |= {slug for slug in checked[vid] if MISSION_SCENARIOS.get(slug) == scenario_slug}
    return passed


def latest_run_facts(db: Session, user: User, architecture_id: str) -> Optional[dict]:
    """Public helper for the mentor: the newest run of one of the user's projects, reduced to codes
    and numbers (no free text). Returns None when there is no run; other users' projects look missing."""
    project = db.get(ArchitectureProject, architecture_id)
    if project is None or project.user_id != user.id:
        raise NotFoundError
    run = (
        db.query(SimulationRun).filter_by(architecture_id=architecture_id)
        .order_by(SimulationRun.created_at.desc(), SimulationRun.id).first()
    )
    if run is None:
        return None
    data = run.results or {}
    result = data.get("result", {})
    return {
        "scenario_slug": data.get("scenario", {}).get("slug"),
        "outcome": result.get("outcome"),
        "success_rate": result.get("metrics", {}).get("success_rate"),
        "bottlenecks": [
            {"kind": b.get("kind"), "component_type": b.get("component_type"), "loss_cause": b.get("loss_cause"), "primary": bool(b.get("primary"))}
            for b in result.get("bottlenecks", [])
        ],
        "recommendation_codes": [r.get("code") for r in result.get("recommendations", [])],
    }
