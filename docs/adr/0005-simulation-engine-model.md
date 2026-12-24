# ADR 0005 — Simulation Engine: a deterministic steady-state flow model

Status: accepted (engine version 1.0.0)

## Context
The product needs learners to see the consequences of design choices (overload, a bottleneck, a failed server,
what a cache or a balancer changes). `CLAUDE.md` (7.2) requires the engine to be deterministic, reproducible,
independent of LLMs, explicit about its simplifications and never presented as a production benchmark.

## Decision
- **Model:** a pure, steady-state flow model (`simulation/engine.py`). Constant offered load enters through the
  clients, is split equally among available destinations, and every component has a capacity (requests or queries per
  second). Excess load is lost at that component. The result gives, per component, received, handled and dropped
  rates, utilization and a status (healthy, near capacity, overloaded, failed, idle, not simulated), plus totals
  and the success rate. The run outcome is healthy (success rate at least 0.99), degraded (at least 0.5) or failing.
- **Component behaviour:** clients are sources; internet and DNS pass traffic through; API servers and servers
  process it; a load balancer splits it and skips failed servers; a cache answers a fraction (`hit_ratio`) and lookups
  beyond its capacity go to the database; each request needs one database read unless the cache answers it;
  message queues and background workers carry no load yet (visual only).
- **Determinism:** no I/O, clock, randomness or LLM. The input is normalized first (defaults filled in, nodes and
  edges sorted, positions and edge ids dropped) so layout changes never change the result, and every iteration is in
  sorted-id order. Failures are picked deterministically (the first `count` components of the given types, ordered by
  id). Numbers are rounded to 3 decimals. A SHA-256 `input_hash` covers the normalized architecture, the scenario and
  `ENGINE_VERSION`.
- **Scenarios** are versioned in code (`scenarios.py`) and mirrored in the `scenarios` table: normal traffic, growing
  traffic (5x, 1,500 requests per second), popular pages (1,500 requests per second that all need data, for the cache
  mission), traffic spike (10x), server failure, peak traffic with a server down (1,500 requests per second and one
  application server failed, for the redundancy mission) and database failure. A run stores the architecture version, the scenario parameters it
  used, the engine version, the input hash and the result, so later edits to a scenario never change a past run. The
  learner can override the load (1 to 100,000 requests per second).
- **Explainability:** every result lists its assumptions (`steady_state`, `equal_split`, `one_read_per_request`,
  `cache_overload_bypass`, `balancer_skips_failed`, `no_latency_model`, `visual_only_ignored`, `not_a_benchmark`).
  Bottlenecks and recommendations are rule based, returned as codes with the measured values (`analysis.py`) and
  translated in the frontend. Utilization thresholds are named constants (near capacity above 0.8, overloaded
  above 1.0).
- **Unsupported input:** a graph with a cycle is rejected with `cycle_not_supported` instead of guessing.
- **Mission use:** a mission requirement can ask for a healthy run of a given scenario at a minimum load on a design
  that satisfies the mission's rules. Each mission names its scenario (`MISSION_SCENARIOS`: Mission 2 uses normal
  traffic, Mission 3 growing traffic, Mission 4 popular pages, Mission 5
  peak traffic with a server down), and a run of another scenario does not count. The check runs on the server; the AI Mentor can only read these results.
- Runs per project are capped at the 50 most recent.

## Alternatives considered
- **Discrete-event simulation with queues and latency:** more realistic, but harder to explain to beginners and much
  more to test. Deferred; latency and queueing are the natural next engine version.
- **Ask an LLM to predict the outcome:** non-reproducible and unverifiable; excluded by the project rules.
- **Randomized load and failures:** would need an explicit seed stored with the run; not needed for the MVP.

## Consequences
- Results are educational. They ignore latency, queues, retries, caching warm-up, network cost and partial
  failures, and the learner is told so with each result.
- Changing a formula or a threshold changes results: bump `ENGINE_VERSION` (it is part of the input hash) and add a
  test with hand-calculated numbers for the change. Old runs keep the version that produced them.
- Message queues and background workers do not yet affect the simulation, so designs that depend on asynchronous
  processing cannot be evaluated until a new engine version models them.
- Failover exists only at the load balancer, which stops sending traffic to failed servers. Clients, DNS and servers
  split traffic equally even when a destination has failed, and a server splits database reads equally among its
  databases. A failed load balancer or database therefore still takes its share of traffic down, and database
  replication is not modelled. Mission 5 teaches redundancy and spare capacity of application servers only.
