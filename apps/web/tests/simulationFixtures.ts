import type { Run } from '@/lib/simulation/types';

const comp = (id: string, type: string, over = {}) => ({
  id, type, status: 'healthy' as const, capacity_rps: 1000, offered_rps: 300, processed_rps: 300, dropped_rps: 0, utilization: 0.3, loss_cause: null, ...over,
});

export function run(over: Partial<Run> = {}, result: Partial<Run['result']> = {}): Run {
  return {
    id: 'run-1',
    architecture_id: 'arch-1',
    architecture_version_number: 1,
    scenario: { slug: 'steady-traffic', version: 1, requests_per_second: 300, failed_components: [] },
    outcome: 'healthy',
    success_rate: 1,
    created_at: '2026-01-01T10:00:00Z',
    engine_version: '1.0.0',
    input_hash: 'abcdef1234567890',
    execution_time_ms: 2,
    result: {
      engine_version: '1.0.0',
      outcome: 'healthy',
      metrics: { offered_rps: 300, successful_rps: 300, failed_rps: 0, success_rate: 1, database_queries_per_second: 300, cache_hit_fraction: null },
      components: [comp('b1', 'browser', { capacity_rps: null, utilization: null }), comp('s1', 'api_server'), comp('d1', 'sql_database')],
      bottlenecks: [],
      recommendations: [{ code: 'design_handles_load', params: {} }],
      assumptions: ['steady_state', 'not_a_benchmark'],
      failed_components: [],
      ignored_components: [],
      ...result,
    },
    ...over,
  };
}

export function overloadedRun(over: Partial<Run> = {}): Run {
  return run(
    { outcome: 'failing', success_rate: 0.2, ...over },
    {
      outcome: 'failing',
      metrics: { offered_rps: 300, successful_rps: 60, failed_rps: 240, success_rate: 0.2, database_queries_per_second: 60, cache_hit_fraction: null },
      components: [
        comp('b1', 'browser', { capacity_rps: null, utilization: null }),
        comp('s1', 'api_server', { status: 'overloaded', capacity_rps: 60, offered_rps: 300, processed_rps: 60, dropped_rps: 240, utilization: 5, loss_cause: 'capacity' }),
        comp('d1', 'sql_database', { offered_rps: 60, processed_rps: 60, utilization: 0.06 }),
      ],
      bottlenecks: [
        { component_id: 's1', component_type: 'api_server', kind: 'overloaded', utilization: 5, offered_rps: 300, capacity_rps: 60, lost_rps: 240, loss_cause: 'capacity', primary: true },
      ],
      recommendations: [{ code: 'add_load_balancer_and_servers', params: { component_id: 's1' } }],
    },
  );
}
