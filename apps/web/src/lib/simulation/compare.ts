import type { Metrics, Run } from './types';

export type Delta = { before: number; after: number; change: number };
export type Comparison = {
  successRate: Delta;
  successfulRps: Delta;
  failedRps: Delta;
  databaseQps: Delta;
  sameScenario: boolean;
  sameLoad: boolean;
  /** Components that were a bottleneck before and are not anymore, and the other way round. */
  resolved: string[];
  introduced: string[];
};

const delta = (before: number, after: number): Delta => ({
  before,
  after,
  change: Math.round((after - before) * 1e6) / 1e6,
});

const bottleneckIds = (run: Run) =>
  new Set(
    run.result.bottlenecks
      .filter((b) => b.kind !== 'near_capacity')
      .map((b) => b.component_id)
      // `no_traffic_source` has no component, so it takes no part in the before/after comparison.
      .filter((id): id is string => id !== null),
  );

/** Pure before/after comparison of two runs (the "before" run is the older design). */
export function compareRuns(before: Run, after: Run): Comparison {
  const m = (r: Run, k: keyof Metrics) => (r.result.metrics[k] as number | null) ?? 0;
  const b = bottleneckIds(before);
  const a = bottleneckIds(after);
  return {
    successRate: delta(m(before, 'success_rate'), m(after, 'success_rate')),
    successfulRps: delta(m(before, 'successful_rps'), m(after, 'successful_rps')),
    failedRps: delta(m(before, 'failed_rps'), m(after, 'failed_rps')),
    databaseQps: delta(m(before, 'database_queries_per_second'), m(after, 'database_queries_per_second')),
    sameScenario: before.scenario.slug === after.scenario.slug,
    sameLoad: before.scenario.requests_per_second === after.scenario.requests_per_second,
    resolved: Array.from(b).filter((id) => !a.has(id)).sort(),
    introduced: Array.from(a).filter((id) => !b.has(id)).sort(),
  };
}

export const percent = (fraction: number) => `${Math.round(fraction * 1000) / 10}%`;
