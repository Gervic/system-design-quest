"""Mission-specific architecture requirements, evaluated against requirements — not against one
reference graph. Many different designs can satisfy the same rule (see PRD BR-004)."""
from collections import deque
from typing import Dict, List

from app.modules.architecture.catalog import CLIENT_TYPES
from app.modules.architecture.graph import ArchitectureGraph

_APP_TYPES = {"api_server", "server"}


def _reaches(graph: ArchitectureGraph, target_types, *stages) -> bool:
    """True when some path leads from a client to a component of `target_types` passing through at least
    one component of each given stage (a set of component types), in any order."""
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
        if types[node] in target_types and flags == everything:
            return True
        for nxt in out[node]:
            state = (nxt, passed(nxt, flags))
            if state not in seen:
                seen.add(state)
                queue.append(state)
    return False


def _reaches_database_through_app(graph: ArchitectureGraph) -> bool:
    return _reaches(graph, {"sql_database"}, _APP_TYPES)


def _reaches_database_through_balancer_and_app(graph: ArchitectureGraph) -> bool:
    return _reaches(graph, {"sql_database"}, {"load_balancer"}, _APP_TYPES)


def _reaches_server_through_internet_and_dns(graph: ArchitectureGraph) -> bool:
    return _reaches(graph, _APP_TYPES, {"internet"}, {"dns"})


def _server_uses_cache_and_database(graph: ArchitectureGraph) -> bool:
    """A server that a client can reach asks a cache first and the database for what the cache misses."""
    types = {n.id: n.type for n in graph.nodes}
    out: Dict[str, List[str]] = {n.id: [] for n in graph.nodes}
    for e in graph.edges:
        if e.source in out and e.target in types:
            out[e.source].append(e.target)
    reachable = {n for n, t in types.items() if t in CLIENT_TYPES}
    queue = deque(reachable)
    while queue:
        for nxt in out[queue.popleft()]:
            if nxt not in reachable:
                reachable.add(nxt)
                queue.append(nxt)
    for node in reachable:
        if types[node] in _APP_TYPES:
            kinds = {types[t] for t in out[node]}
            if {"cache", "sql_database"} <= kinds:
                return True
    return False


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
    "how-internet-works": {
        "has_client": lambda g: _has(g, CLIENT_TYPES),
        "has_application_server": lambda g: _has(g, _APP_TYPES),
        "has_internet": lambda g: _has(g, {"internet"}),
        "has_dns": lambda g: _has(g, {"dns"}),
        "client_reaches_server_through_internet_and_dns": _reaches_server_through_internet_and_dns,
    },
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
    "make-it-faster": {
        "has_client": lambda g: _has(g, CLIENT_TYPES),
        "has_application_server": lambda g: _has(g, _APP_TYPES),
        "has_database": lambda g: _has(g, {"sql_database"}),
        "has_cache": lambda g: _has(g, {"cache"}),
        "client_reaches_database_through_server": _reaches_database_through_app,
        "server_uses_cache_and_database": _server_uses_cache_and_database,
    },
}

# Mission 5 needs the same structure as Mission 3 (a load balancer in front of redundant servers). What is new
# is not structural: the design must keep serving when a server fails, and the simulation decides that.
MISSION_RULES["never-go-down"] = MISSION_RULES["handle-traffic"]


def check_mission(graph: ArchitectureGraph, mission_slug: str) -> List[dict]:
    """Rule results for a mission. Unknown missions have no architecture rules."""
    rules = MISSION_RULES.get(mission_slug, {})
    return [{"rule": name, "met": bool(predicate(graph))} for name, predicate in rules.items()]
