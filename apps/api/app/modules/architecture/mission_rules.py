"""Mission-specific architecture requirements, evaluated against requirements — not against one
reference graph. Many different designs can satisfy the same rule (see PRD BR-004)."""
from collections import deque
from typing import Dict, List

from app.modules.architecture.catalog import CLIENT_TYPES
from app.modules.architecture.graph import ArchitectureGraph

_APP_TYPES = {"api_server", "server"}


def _reaches_database_through_app(graph: ArchitectureGraph) -> bool:
    types = {n.id: n.type for n in graph.nodes}
    out: Dict[str, List[str]] = {n.id: [] for n in graph.nodes}
    for e in graph.edges:
        if e.source in out and e.target in types:
            out[e.source].append(e.target)
    # BFS over (node, already passed through an application server)
    queue = deque((n, False) for n, t in types.items() if t in CLIENT_TYPES)
    seen = set(queue)
    while queue:
        node, via_app = queue.popleft()
        if types[node] == "sql_database" and via_app:
            return True
        for nxt in out[node]:
            state = (nxt, via_app or types[nxt] in _APP_TYPES)
            if state not in seen:
                seen.add(state)
                queue.append(state)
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
}


def check_mission(graph: ArchitectureGraph, mission_slug: str) -> List[dict]:
    """Rule results for a mission. Unknown missions have no architecture rules."""
    rules = MISSION_RULES.get(mission_slug, {})
    return [{"rule": name, "met": bool(predicate(graph))} for name, predicate in rules.items()]
