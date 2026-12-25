"""Builds the mentor's context from deterministic sources only (missions, architecture validation,
simulation results). Everything is reduced to codes and counts so that learner-written labels or text
can never reach a provider as if they were instructions."""
from collections import Counter
from typing import Optional

from sqlalchemy.orm import Session

from app.core.models import User
from app.modules.ai.providers.base import MentorContext, SimulationFacts
from app.modules.architecture import service as architecture
from app.modules.architecture.validation import validate_graph
from app.modules.gamification import levels
from app.modules.missions import service as missions
from app.modules.simulation import service as simulation

LEVEL_BY_STAGE = {
    "tech_explorer": "beginner", "junior_engineer": "beginner", "software_engineer": "intermediate",
    "senior_engineer": "advanced", "solution_architect": "advanced",
}


class ContextNotFoundError(Exception):
    """The mission or architecture does not exist or is not the user's."""


def _locale(user: User, requested: Optional[str] = None) -> str:
    language = requested or (user.profile.language if user.profile else None)
    return "pt-BR" if language == "pt-BR" else "en"


def build_context(
    db: Session, user: User, mission_id: Optional[str], architecture_id: Optional[str], language: Optional[str] = None
) -> MentorContext:
    xp = (user.profile.total_xp if user.profile else 0) or 0
    stage = levels.career_for(xp)
    base = dict(locale=_locale(user, language), career_stage=stage, level=LEVEL_BY_STAGE.get(stage, "beginner"))

    mission_slug, met, unmet = None, (), ()
    if mission_id:
        try:
            mission = missions.get_mission(db, user, mission_id)
        except missions.NotFoundError:
            raise ContextNotFoundError
        mission_slug = mission.slug
        completion = [r for r in mission.requirements if r.kind == "completion"]
        met = tuple(sorted({r.type for r in completion if r.met}))
        unmet = tuple(sorted({r.type for r in completion if not r.met}))

    if not architecture_id:
        return MentorContext(mission_slug=mission_slug, met_requirements=met, unmet_requirements=unmet, **base)

    try:
        _project, _version, graph = architecture.load_graph_for_user(db, user, architecture_id)
        sim = simulation.latest_run_facts(db, user, architecture_id)
    except (architecture.NotFoundError, simulation.NotFoundError):
        raise ContextNotFoundError
    except architecture.StoredDataError:
        return MentorContext(mission_slug=mission_slug, met_requirements=met, unmet_requirements=unmet, **base)

    types = {n.id: n.type for n in graph.nodes}
    facts = None
    if sim:
        facts = SimulationFacts(
            scenario_slug=sim["scenario_slug"], outcome=sim["outcome"], success_rate=sim["success_rate"],
            bottlenecks=tuple((b["kind"], b["component_type"], b["loss_cause"], b["primary"]) for b in sim["bottlenecks"]),
            recommendation_codes=tuple(sim["recommendation_codes"]),
        )
    return MentorContext(
        mission_slug=mission_slug, met_requirements=met, unmet_requirements=unmet,
        has_architecture=bool(graph.nodes),
        components=dict(Counter(n.type for n in graph.nodes)),
        connections=tuple(sorted({(types.get(e.source, "?"), types.get(e.target, "?")) for e in graph.edges})),
        issue_codes=tuple(dict.fromkeys(i.code for i in validate_graph(graph))),
        simulation=facts, **base,
    )
