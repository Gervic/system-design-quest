export type Scenario = {
  id: string;
  slug: string;
  version: number;
  name: string;
  description: string | null;
  requests_per_second: number;
  failed_components: string[];
};

export type ComponentStatus = 'healthy' | 'saturated' | 'overloaded' | 'failed' | 'idle' | 'ignored';
export type Outcome = 'healthy' | 'degraded' | 'failing';

export type ComponentResult = {
  id: string;
  type: string;
  status: ComponentStatus;
  capacity_rps: number | null;
  offered_rps: number;
  processed_rps: number;
  dropped_rps: number;
  utilization: number | null;
  loss_cause: string | null;
};

export type Bottleneck = {
  component_id: string;
  component_type: string;
  kind: 'overloaded' | 'failed' | 'near_capacity' | 'no_traffic_source';
  utilization: number | null;
  offered_rps: number;
  capacity_rps: number | null;
  lost_rps: number;
  loss_cause: string | null;
  primary: boolean;
};

export type Recommendation = { code: string; params?: Record<string, string | number> };

export type Metrics = {
  offered_rps: number;
  successful_rps: number;
  failed_rps: number;
  success_rate: number;
  database_queries_per_second: number;
  cache_hit_fraction: number | null;
};

export type SimulationResult = {
  engine_version: string;
  outcome: Outcome;
  metrics: Metrics;
  components: ComponentResult[];
  bottlenecks: Bottleneck[];
  recommendations: Recommendation[];
  assumptions: string[];
  failed_components: string[];
  ignored_components: string[];
};

export type RunSummary = {
  id: string;
  architecture_id: string;
  architecture_version_number: number;
  scenario: { slug: string; version: number; requests_per_second: number; failed_components: string[] };
  outcome: Outcome;
  success_rate: number;
  created_at: string;
};

export type Run = RunSummary & {
  engine_version: string;
  input_hash: string;
  execution_time_ms: number | null;
  result: SimulationResult;
};
