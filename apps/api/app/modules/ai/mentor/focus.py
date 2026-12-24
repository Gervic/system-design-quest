"""Deterministic choice of what the mentor talks about. Pure: no I/O, no LLM.

Grounding the conversation here (instead of letting a model decide) keeps the mentor consistent with
the validation and simulation results the learner sees.
"""
from typing import Optional

from app.modules.ai.providers.base import Focus, MentorContext

KNOWN_ISSUES = {"no_client", "disconnected_node", "cycle_detected"}


def _grounded_bottleneck(ctx: MentorContext) -> Optional[Focus]:
    sim = ctx.simulation
    if sim is None or sim.outcome in (None, "healthy"):
        return None
    ordered = sorted(sim.bottlenecks, key=lambda b: (not b[3],))  # primary first
    for kind, ctype, _cause, _primary in ordered:
        if kind == "overloaded":
            return Focus("bottleneck_overloaded", ctype)
        if kind == "failed":
            return Focus("bottleneck_failed", ctype)
        if kind == "no_traffic_source":
            return Focus("issue_no_client")
    return None


def select_focus(ctx: MentorContext) -> Focus:
    wants_build = "build_architecture" in ctx.unmet_requirements
    if not ctx.has_architecture:
        return Focus("requirement_architecture") if wants_build or ctx.mission_slug else Focus("start")
    found = _grounded_bottleneck(ctx)
    if found:
        return found
    for code in ctx.issue_codes:
        if code in KNOWN_ISSUES:
            return Focus(f"issue_{code}")
    if "complete_lesson" in ctx.unmet_requirements:
        return Focus("requirement_lesson")
    if wants_build:
        return Focus("requirement_architecture")
    if "simulation_passed" in ctx.unmet_requirements:
        return Focus("requirement_simulation")
    if ctx.components.get("cache"):
        return Focus("cache_decision", "cache")
    return Focus("design_reflection")
