"""Simulation Engine constants and types.

The engine is a deterministic, steady-state *educational* model. It is not a cloud emulator and
its numbers are not production benchmarks (PRD 10.4, CLAUDE.md 7.2).
"""

ENGINE_VERSION = "1.0.0"

# Roles, decided by the component registry's type ids (never by display labels).
CLIENT_TYPES = frozenset({"browser", "mobile_app"})
PASS_THROUGH_TYPES = frozenset({"internet", "dns"})
APP_TYPES = frozenset({"api_server", "server"})
# No simulation behaviour yet (catalog: simulated=False for queue/worker): they carry no load.
IGNORED_TYPES = frozenset({"message_queue", "background_worker"})

# Utilization thresholds (fraction of capacity). Named, documented, tunable.
SATURATED_FROM = 0.8  # above this a component is close to its limit
OVERLOADED_FROM = 1.0  # above this it cannot serve everything offered

# Run outcome thresholds on the overall success rate.
HEALTHY_FROM = 0.99
DEGRADED_FROM = 0.5

ROUND_DIGITS = 3

# Assumptions reported with every result, so the learner knows what the model simplifies.
ASSUMPTIONS = [
    "steady_state",  # constant traffic; no ramp-up, queueing or time dimension
    "equal_split",  # traffic splits equally among available destinations
    "one_read_per_request",  # each request needs one database read unless the cache answers it
    "cache_overload_bypass",  # lookups above a cache's capacity go straight to the database
    "balancer_skips_failed",  # a load balancer stops sending traffic to failed servers
    "no_latency_model",  # latency is not modeled in this engine version
    "visual_only_ignored",  # message queues and workers carry no load yet
    "not_a_benchmark",  # numbers explain concepts; they are not production performance figures
]


class SimulationInputError(Exception):
    """The architecture cannot be simulated by this scenario/engine version."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code
