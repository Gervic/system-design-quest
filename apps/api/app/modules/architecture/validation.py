"""Authoritative, pure validation of an architecture graph.

Errors make a graph structurally invalid (it cannot be saved). Warnings are design guidance
shown to the learner and never block saving: a half-built architecture is a normal work in
progress. Messages are localized by the frontend from `code` and `params`.
"""
import math
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from app.modules.architecture.catalog import CLIENT_TYPES, COMPONENTS, ComponentType, ConfigField
from app.modules.architecture.graph import ArchitectureGraph


@dataclass
class Issue:
    code: str
    severity: str  # "error" | "warning"
    node_id: Optional[str] = None
    edge_id: Optional[str] = None
    params: Dict[str, object] = field(default_factory=dict)


def _check_field(spec: ConfigField, value: object) -> Optional[str]:
    """Return a reason code if `value` is invalid for `spec`."""
    if spec.kind == "enum":
        return None if isinstance(value, str) and value in spec.choices else "not_a_valid_choice"
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return "wrong_type"
    if spec.kind == "int" and not isinstance(value, int):
        return "wrong_type"
    if not math.isfinite(value):
        return "out_of_range"
    if (spec.minimum is not None and value < spec.minimum) or (spec.maximum is not None and value > spec.maximum):
        return "out_of_range"
    return None


def _validate_config(node_id: str, component: ComponentType, config: dict) -> List[Issue]:
    issues: List[Issue] = []
    specs = {f.name: f for f in component.config}
    for name, value in config.items():
        spec = specs.get(name)
        if spec is None:
            issues.append(Issue("unknown_config_field", "error", node_id=node_id, params={"field": name}))
            continue
        reason = _check_field(spec, value)
        if reason:
            issues.append(Issue("invalid_config", "error", node_id=node_id, params={"field": name, "reason": reason}))
    return issues


def _has_cycle(adjacency: Dict[str, List[str]]) -> bool:
    WHITE, GREY, BLACK = 0, 1, 2
    state: Dict[str, int] = defaultdict(int)
    for start in list(adjacency):
        if state[start] != WHITE:
            continue
        stack = [(start, iter(adjacency[start]))]
        state[start] = GREY
        while stack:
            node, children = stack[-1]
            for child in children:
                if state[child] == GREY:
                    return True
                if state[child] == WHITE:
                    state[child] = GREY
                    stack.append((child, iter(adjacency[child])))
                    break
            else:
                state[node] = BLACK
                stack.pop()
    return False


def validate_graph(graph: ArchitectureGraph) -> List[Issue]:
    issues: List[Issue] = []
    nodes_by_id: Dict[str, str] = {}  # id -> type (first occurrence wins)

    for node in graph.nodes:
        if node.id in nodes_by_id:
            issues.append(Issue("duplicate_node_id", "error", node_id=node.id))
            continue
        nodes_by_id[node.id] = node.type
        component = COMPONENTS.get(node.type)
        if component is None:
            issues.append(Issue("unknown_component_type", "error", node_id=node.id, params={"type": node.type}))
            continue
        issues.extend(_validate_config(node.id, component, node.config))
        if not component.simulated:
            issues.append(Issue("visual_only_component", "warning", node_id=node.id, params={"type": node.type}))

    seen_edge_ids = set()
    seen_pairs = set()
    valid_edges = []
    for edge in graph.edges:
        if edge.id in seen_edge_ids:
            issues.append(Issue("duplicate_edge_id", "error", edge_id=edge.id))
            continue
        seen_edge_ids.add(edge.id)
        missing = [n for n in (edge.source, edge.target) if n not in nodes_by_id]
        if missing:
            issues.append(Issue("edge_unknown_node", "error", edge_id=edge.id, params={"node_ids": missing}))
            continue
        if edge.source == edge.target:
            issues.append(Issue("self_loop", "error", edge_id=edge.id, node_id=edge.source))
            continue
        if (edge.source, edge.target) in seen_pairs:
            issues.append(Issue("duplicate_edge", "error", edge_id=edge.id))
            continue
        seen_pairs.add((edge.source, edge.target))
        source_type, target_type = nodes_by_id[edge.source], nodes_by_id[edge.target]
        source_component = COMPONENTS.get(source_type)
        if source_component is not None and target_type in COMPONENTS and target_type not in source_component.connects_to:
            issues.append(
                Issue("connection_not_allowed", "error", edge_id=edge.id,
                      params={"source_type": source_type, "target_type": target_type})
            )
            continue
        valid_edges.append(edge)

    if any(i.severity == "error" for i in issues):
        return issues  # guidance on a structurally broken graph would be noise

    # ---- design guidance (warnings) ----
    if not graph.nodes:
        return [Issue("empty_architecture", "warning")]
    connected = {e.source for e in valid_edges} | {e.target for e in valid_edges}
    for node in graph.nodes:
        if node.id not in connected and len(graph.nodes) > 1:
            issues.append(Issue("disconnected_node", "warning", node_id=node.id))
    if not any(t in CLIENT_TYPES for t in nodes_by_id.values()):
        issues.append(Issue("no_client", "warning"))
    adjacency: Dict[str, List[str]] = {n: [] for n in nodes_by_id}
    for e in valid_edges:
        adjacency[e.source].append(e.target)
    if _has_cycle(adjacency):
        issues.append(Issue("cycle_detected", "warning"))
    return issues


def has_errors(issues: List[Issue]) -> bool:
    return any(i.severity == "error" for i in issues)
