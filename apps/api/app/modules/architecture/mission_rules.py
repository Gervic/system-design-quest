"""Mission-specific architecture requirements, evaluated against requirements — not against one
reference graph. Many different designs can satisfy the same rule (see PRD BR-004)."""
from collections import deque
from typing import Dict, List

from app.modules.architecture.catalog import CLIENT_TYPES
from app.modules.architecture.graph import ArchitectureGraph

_APP_TYPES = {"api_server", "server"}


def _reaches_database_through(graph: ArchitectureGraph, *stages) -> bool:
    """True when some path leads from a client to a database passing through at least one component
    of each given stage (a set of component types), in any order."""
    types = {n.id: n.type for n in graph.nodes}
    out: Dict[str, List[str]] = {n.id: [] for n in graph.nodes}
    for e in graph.edges:
        if e.source in out and e.target in types:
            out[e.source].append(e.target)

    def passed(node: str, flags: int) -> int:
        for i, stage in enumerate(stages):
            if types[node] in stage:
                flags |= 1 << i
        return flags

    everything = (1 << len(stages)) - 1
    # BFS over (node, which stages the path has already gone through)
    queue = deque((n, passed(n, 0)) for n, t in types.items() if t in CLIENT_TYPES)
    seen = set(queue)
    while queue:
        node, flags = queue.popleft()
        if types[node] == "sql_database" and flags == everything:
            return True
        for nxt in out[node]:
            state = (nxt, passed(nxt, flags))
            if state not in seen:
                seen.add(state)
                queue.append(state)
    return False


def _reaches_database_through_app(graph: ArchitectureGraph) -> bool:
    return _reaches_database_through(graph, _APP_TYPES)


def _reaches_database_through_balancer_and_app(graph: ArchitectureGraph) -> bool:
    return _reaches_database_through(graph, {"load_balancer"}, _APP_TYPES)


def _count(graph: ArchitectureGraph, types) -> int:
    return sum(1 for n in graph.nodes if n.type in types)


def _balancer_feeds_two_servers(graph: ArchitectureGraph) -> bool:
    types = {n.id: n.type for n in graph.nodes}
    for balancer in (n.id for n in graph.nodes if n.type == "load_balancer"):
        targets = {e.target for e in graph.edges if e.source == balancer and types.get(e.target) in _APP_TYPES}
        if len(targets) >= 2:
            return True
    return False


def _has(graph: ArchitectureGraph, types) -> bool:
    return any(n.type in types for n in graph.nodes)


# mission slug -> {rule id: predicate}
MISSION_RULES = {
    "build-first-app": {
        "has_client": lambda g: _has(g, CLIENT_TYPES),
        "has_application_server": lambda g: _has(g, _APP_TYPES),
        "has_database": lambda g: _has(g, {"sql_database"}),
        "client_reaches_database_through_server": _reaches_database_through_app,
    },
    "handle-traffic": {
        "has_client": lambda g: _has(g, CLIENT_TYPES),
        "has_load_balancer": lambda g: _has(g, {"load_balancer"}),
        "has_two_application_servers": lambda g: _count(g, _APP_TYPES) >= 2,
        "has_database": lambda g: _has(g, {"sql_database"}),
        "balancer_feeds_two_servers": _balancer_feeds_two_servers,
        "client_reaches_database_through_balancer": _reaches_database_through_balancer_and_app,
    },
}


def check_mission(graph: ArchitectureGraph, mission_slug: str) -> List[dict]:
    """Rule results for a mission. Unknown missions have no architecture rules."""
    rules = MISSION_RULES.get(mission_slug, {})
    return [{"rule": name, "met": bool(predicate(graph))} for name, predicate in rules.items()]
