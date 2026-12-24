"""Pure steady-state flow model. Same normalized input + ENGINE_VERSION => same result.

No I/O, no clock, no randomness, no LLM. Iteration order is always sorted by id.
"""
import hashlib
import json
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

from app.modules.architecture.catalog import COMPONENTS
from app.modules.architecture.graph import ArchitectureGraph
from app.modules.simulation import domain as d
from app.modules.simulation.analysis import analyze


def _r(x: float) -> float:
    return round(x, d.ROUND_DIGITS)


# ------------------------------------------------------------------ normalization
def normalize_architecture(graph: ArchitectureGraph) -> dict:
    """Canonical, layout-independent form: defaults filled in, sorted, positions/edge ids dropped."""
    nodes = []
    for n in sorted(graph.nodes, key=lambda n: n.id):
        spec = COMPONENTS[n.type]
        config = {f.name: f.default for f in spec.config}
        config.update(n.config)
        nodes.append({"id": n.id, "type": n.type, "config": dict(sorted(config.items()))})
    edges = sorted(({"source": e.source, "target": e.target} for e in graph.edges), key=lambda e: (e["source"], e["target"]))
    return {"nodes": nodes, "edges": edges}


def resolve_failures(architecture: dict, failures: List[dict]) -> List[str]:
    """Deterministically picks which components fail: the first `count` (by id) of the given types."""
    failed: List[str] = []
    for rule in failures:
        candidates = [n["id"] for n in architecture["nodes"] if n["type"] in rule["component_types"] and n["id"] not in failed]
        failed.extend(candidates[: rule["count"]])
    return sorted(failed)


def input_hash(architecture: dict, scenario: dict) -> str:
    payload = {"engine_version": d.ENGINE_VERSION, "architecture": architecture, "scenario": scenario}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# ------------------------------------------------------------------ simulation
def _topological_order(nodes: List[str], out: Dict[str, List[str]]) -> List[str]:
    indegree = {n: 0 for n in nodes}
    for n in nodes:
        for t in out[n]:
            indegree[t] += 1
    ready = sorted(n for n in nodes if indegree[n] == 0)
    order: List[str] = []
    while ready:
        n = ready.pop(0)
        order.append(n)
        for t in out[n]:
            indegree[t] -= 1
            if indegree[t] == 0:
                ready.append(t)
                ready.sort()
    if len(order) != len(nodes):
        raise d.SimulationInputError("cycle_not_supported")
    return order


def simulate(architecture: dict, scenario: dict, failed: List[str]) -> dict:
    """architecture: output of normalize_architecture. scenario: {"requests_per_second": int, ...}.
    failed: ids of failed components (see resolve_failures)."""
    offered = float(scenario["requests_per_second"])
    failed_set = set(failed)
    info = {n["id"]: n for n in architecture["nodes"]}
    ignored = sorted(i for i, n in info.items() if n["type"] in d.IGNORED_TYPES)
    flow_ids = [i for i in sorted(info) if info[i]["type"] not in d.IGNORED_TYPES]

    out: Dict[str, List[str]] = {i: [] for i in flow_ids}
    for e in architecture["edges"]:
        if e["source"] in out and e["target"] in out:
            out[e["source"]].append(e["target"])
    for i in out:
        out[i].sort()

    cap = lambda i: 0.0 if i in failed_set else float(info[i]["config"].get("capacity_rps", info[i]["config"].get("capacity_qps", 0)))  # noqa: E731
    inflow: Dict[str, float] = defaultdict(float)
    processed: Dict[str, float] = defaultdict(float)
    dropped: Dict[str, float] = defaultdict(float)
    drop_cause: Dict[str, str] = {}

    def lose(node: str, amount: float, cause: str) -> None:
        if amount > 0:
            dropped[node] += amount
            drop_cause.setdefault(node, cause)

    def split(node: str, amount: float, targets: List[str], cause: str) -> None:
        if not targets:
            lose(node, amount, cause)
            return
        for t in targets:
            inflow[t] += amount / len(targets)

    order = _topological_order(flow_ids, out)

    clients = [i for i in flow_ids if info[i]["type"] in d.CLIENT_TYPES]
    # With no clients nothing enters the system: successful traffic stays 0.
    for c in clients:
        inflow[c] += offered / len(clients)

    terminal_handled: Dict[str, float] = {}
    for n in order:
        t = info[n]["type"]
        x = inflow[n]
        if t in d.CLIENT_TYPES:
            if n in failed_set:
                lose(n, x, "failed")
            else:
                processed[n] = x
                split(n, x, out[n], "no_route")
        elif t in d.PASS_THROUGH_TYPES:
            if n in failed_set:
                lose(n, x, "failed")
            else:
                processed[n] = x
                split(n, x, out[n], "no_route")
        elif t == "load_balancer":
            served = min(x, cap(n))
            processed[n] = served
            lose(n, x - served, "failed" if n in failed_set else "capacity")
            healthy = [tg for tg in out[n] if tg not in failed_set]
            split(n, served, healthy, "no_healthy_backend")
            if not healthy and served:
                processed[n] = 0.0  # nothing was actually forwarded
        elif t in d.APP_TYPES:
            handled = min(x, cap(n))
            processed[n] = handled
            lose(n, x - handled, "failed" if n in failed_set else "capacity")
            app_children = [tg for tg in out[n] if info[tg]["type"] in d.APP_TYPES]
            if app_children:
                split(n, handled, app_children, "no_route")  # forwards; the chain's end does the work
            else:
                terminal_handled[n] = handled
        # cache / sql_database are resolved below, once every server's demand is known.

    # ---- cache and database, shared by every terminal application server
    def children(n: str, kind: str) -> List[str]:
        return [tg for tg in out[n] if info[tg]["type"] == kind]

    lookups: Dict[str, float] = defaultdict(float)
    for s, h in terminal_handled.items():
        caches = children(s, "cache")
        for c in caches:
            lookups[c] += h / len(caches)
    cache_served_frac: Dict[str, float] = {}
    for c in sorted(lookups):
        inflow[c] = lookups[c]
        served = min(lookups[c], cap(c))
        processed[c] = served
        cache_served_frac[c] = served / lookups[c] if lookups[c] else 0.0

    p_hit: Dict[str, float] = {}
    db_demand: Dict[str, float] = defaultdict(float)
    for s, h in sorted(terminal_handled.items()):
        dbs = children(s, "sql_database")
        caches = children(s, "cache")
        hit = sum(cache_served_frac[c] * float(info[c]["config"]["hit_ratio"]) for c in caches) / len(caches) if caches else 0.0
        p_hit[s] = hit if dbs else 1.0
        for db in dbs:
            db_demand[db] += h * (1 - hit) / len(dbs)

    db_ok: Dict[str, float] = {}
    for db in sorted(db_demand):
        inflow[db] = db_demand[db]
        served = min(db_demand[db], cap(db))
        processed[db] = served
        db_ok[db] = served / db_demand[db] if db_demand[db] else 1.0
        lose(db, db_demand[db] - served, "failed" if db in failed_set else "capacity")

    successful = 0.0
    for s, h in sorted(terminal_handled.items()):
        dbs = children(s, "sql_database")
        if not dbs:
            successful += h
            continue
        hit = p_hit[s]
        successful += h * hit + sum((h * (1 - hit) / len(dbs)) * db_ok[db] for db in dbs)

    if not clients:
        successful = 0.0
    successful = min(successful, offered)

    # ---- per-component metrics
    components = []
    for i in sorted(info):
        t = info[i]["type"]
        if i in ignored:
            components.append({"id": i, "type": t, "status": "ignored", "capacity_rps": None, "offered_rps": 0.0,
                               "processed_rps": 0.0, "dropped_rps": 0.0, "utilization": None, "loss_cause": None})
            continue
        capacity: Optional[float] = None
        if t in d.APP_TYPES or t in ("load_balancer", "cache"):
            capacity = float(info[i]["config"]["capacity_rps"])
        elif t == "sql_database":
            capacity = float(info[i]["config"]["capacity_qps"])
        offered_i = inflow[i]
        util = (offered_i / capacity) if capacity else None
        if i in failed_set:
            status = "failed"
        elif util is not None and util > d.OVERLOADED_FROM:
            status = "overloaded"
        elif util is not None and util > d.SATURATED_FROM:
            status = "saturated"
        elif offered_i == 0 and t not in d.CLIENT_TYPES:
            status = "idle"
        else:
            status = "healthy"
        components.append({
            "id": i, "type": t, "status": status, "capacity_rps": capacity and _r(capacity),
            "offered_rps": _r(offered_i), "processed_rps": _r(processed[i]), "dropped_rps": _r(dropped[i]),
            "utilization": None if util is None else _r(util), "loss_cause": drop_cause.get(i),
        })

    success_rate = successful / offered if offered else 0.0
    outcome = "healthy" if success_rate >= d.HEALTHY_FROM else "degraded" if success_rate >= d.DEGRADED_FROM else "failing"
    metrics = {
        "offered_rps": _r(offered), "successful_rps": _r(successful), "failed_rps": _r(offered - successful),
        "success_rate": _r(success_rate), "database_queries_per_second": _r(sum(db_demand.values())),
        "cache_hit_fraction": _r(sum(p_hit.get(s, 0.0) * terminal_handled[s] for s in terminal_handled) / sum(terminal_handled.values())) if sum(terminal_handled.values()) else 0.0,
    }
    bottlenecks, recommendations = analyze(components, architecture, failed_set, metrics, no_clients=not clients)
    return {
        "engine_version": d.ENGINE_VERSION,
        "outcome": outcome,
        "metrics": metrics,
        "components": components,
        "bottlenecks": bottlenecks,
        "recommendations": recommendations,
        "assumptions": list(d.ASSUMPTIONS),
        "failed_components": sorted(failed_set),
        "ignored_components": ignored,
    }
