"""Explainable bottleneck detection and didactic recommendations (rule based, deterministic).

Everything is reported as codes + numeric params; the frontend localizes the wording.
"""
from typing import List, Set, Tuple

from app.modules.simulation import domain as d


def _lost(c: dict) -> float:
    return c["dropped_rps"]


def analyze(components: List[dict], architecture: dict, failed: Set[str], metrics: dict, no_clients: bool) -> Tuple[List[dict], List[dict]]:
    by_status = lambda status: [c for c in components if c["status"] == status]  # noqa: E731
    overloaded = sorted(by_status("overloaded"), key=lambda c: (-_lost(c), -(c["utilization"] or 0), c["id"]))
    saturated = sorted(by_status("saturated"), key=lambda c: (-(c["utilization"] or 0), c["id"]))
    failed_components = sorted(by_status("failed"), key=lambda c: (-_lost(c), c["id"]))

    def entry(c: dict, kind: str) -> dict:
        return {
            "component_id": c["id"], "component_type": c["type"], "kind": kind, "utilization": c["utilization"],
            "offered_rps": c["offered_rps"], "capacity_rps": c["capacity_rps"], "lost_rps": c["dropped_rps"],
            "loss_cause": c["loss_cause"], "primary": False,
        }

    bottlenecks = [entry(c, "overloaded") for c in overloaded] + [entry(c, "failed") for c in failed_components] \
        + [entry(c, "near_capacity") for c in saturated]
    if no_clients:
        bottlenecks.insert(0, {"component_id": None, "component_type": None, "kind": "no_traffic_source", "utilization": None,
                               "offered_rps": metrics["offered_rps"], "capacity_rps": None, "lost_rps": metrics["offered_rps"],
                               "loss_cause": "no_client", "primary": False})
    # The primary bottleneck is where the most traffic is actually lost.
    candidates = [b for b in bottlenecks if b["kind"] in ("overloaded", "failed", "no_traffic_source") and b["lost_rps"] > 0]
    if candidates:
        max(candidates, key=lambda b: (b["lost_rps"], b["kind"] == "overloaded")) ["primary"] = True

    types = [n["type"] for n in architecture["nodes"]]
    has = lambda *ts: any(t in ts for t in types)  # noqa: E731
    app_count = sum(1 for t in types if t in d.APP_TYPES)
    recs: List[dict] = []

    if no_clients:
        recs.append({"code": "add_client", "params": {}})
    for c in overloaded:
        t = c["type"]
        if t in d.APP_TYPES:
            code = "add_application_servers" if has("load_balancer") else "add_load_balancer_and_servers"
            recs.append({"code": code, "params": {"component_id": c["id"]}})
        elif t == "load_balancer":
            recs.append({"code": "raise_load_balancer_capacity", "params": {"component_id": c["id"]}})
        elif t == "sql_database":
            recs.append({"code": "reduce_database_load" if has("cache") else "add_cache", "params": {"component_id": c["id"]}})
        elif t == "cache":
            recs.append({"code": "raise_cache_capacity", "params": {"component_id": c["id"]}})
    for c in saturated:
        if c["type"] == "sql_database" and not has("cache"):
            recs.append({"code": "add_cache", "params": {"component_id": c["id"]}})
    if metrics["failed_rps"] > 0:
        for c in failed_components:
            t = c["type"]
            group = d.APP_TYPES if t in d.APP_TYPES else {t}
            if t in (d.APP_TYPES | {"sql_database", "load_balancer"}) and sum(1 for x in types if x in group) <= 1:
                recs.append({"code": "single_point_of_failure", "params": {"component_id": c["id"], "component_type": t}})
    if failed and metrics["failed_rps"] == 0 and not no_clients:
        # Positive feedback: the design kept serving everything despite the failure.
        recs.append({"code": "failure_absorbed", "params": {"failed_components": sorted(failed)}})
    if not recs and not no_clients and not failed and metrics["success_rate"] >= d.HEALTHY_FROM:
        recs.append({"code": "design_handles_load", "params": {}})
    # de-duplicate while keeping order
    seen, unique = set(), []
    for r in recs:
        key = (r["code"], repr(sorted(r["params"].items())))
        if key not in seen:
            seen.add(key)
            unique.append(r)
    return bottlenecks, unique
