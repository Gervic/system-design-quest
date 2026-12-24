"""Component registry for the Architecture Builder.

This is the single source of truth for component types, their configurable properties and the
connections they allow. Behaviour is never inferred from display labels (CLAUDE.md 7.1).
Display names and educational descriptions live in the frontend message catalogs, keyed by `type`.
"""
from dataclasses import dataclass
from typing import Dict, FrozenSet, Optional, Tuple


@dataclass(frozen=True)
class ConfigField:
    name: str  # units are part of the name (e.g. capacity_rps)
    kind: str  # "int" | "float" | "enum"
    default: object
    unit: Optional[str] = None
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    choices: Tuple[str, ...] = ()


@dataclass(frozen=True)
class ComponentType:
    type: str
    category: str
    # False until the Simulation Engine models this component: it is shown as visual-only.
    simulated: bool
    connects_to: FrozenSet[str]
    config: Tuple[ConfigField, ...] = ()


def _rps(default: int) -> ConfigField:
    return ConfigField("capacity_rps", "int", default, unit="requests/second", minimum=1, maximum=1_000_000)


_CLIENTS = {"browser", "mobile_app"}
_ENTRY = {"load_balancer", "api_server", "server"}
_BACKENDS = {"api_server", "server"}

COMPONENTS: Dict[str, ComponentType] = {
    c.type: c
    for c in [
        ComponentType("browser", "client", True, frozenset({"internet", "dns"} | _ENTRY)),
        ComponentType("mobile_app", "client", True, frozenset({"internet", "dns"} | _ENTRY)),
        ComponentType("internet", "network", True, frozenset({"dns"} | _ENTRY)),
        ComponentType("dns", "network", False, frozenset(_ENTRY)),
        ComponentType(
            "api_server", "application", True,
            frozenset({"sql_database", "cache", "message_queue"} | _BACKENDS),
            (_rps(1000),),
        ),
        ComponentType(
            "server", "infrastructure", True,
            frozenset({"sql_database", "cache", "message_queue"} | _BACKENDS),
            (_rps(1000),),
        ),
        ComponentType(
            "load_balancer", "infrastructure", True, frozenset(_BACKENDS),
            (_rps(10000), ConfigField("algorithm", "enum", "round_robin", choices=("round_robin", "least_connections"))),
        ),
        ComponentType(
            "sql_database", "storage", True, frozenset(),
            (ConfigField("capacity_qps", "int", 500, unit="queries/second", minimum=1, maximum=1_000_000),),
        ),
        ComponentType(
            "cache", "performance", True, frozenset(),
            (_rps(5000), ConfigField("hit_ratio", "float", 0.8, unit="fraction", minimum=0.0, maximum=1.0)),
        ),
        ComponentType(
            "message_queue", "messaging", False, frozenset({"background_worker"}),
            (ConfigField("max_queue_depth", "int", 10000, unit="messages", minimum=1, maximum=10_000_000),),
        ),
        ComponentType(
            "background_worker", "processing", False, frozenset({"sql_database", "cache"}),
            (ConfigField("throughput_per_second", "int", 100, unit="jobs/second", minimum=1, maximum=1_000_000),),
        ),
    ]
}

CLIENT_TYPES = frozenset(t for t, c in COMPONENTS.items() if c.category == "client")
