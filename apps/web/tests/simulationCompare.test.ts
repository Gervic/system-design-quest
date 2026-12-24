import { compareRuns, percent } from '@/lib/simulation/compare';
import { componentLabels } from '@/lib/simulation/labels';
import { overloadedRun, run } from './simulationFixtures';

describe('compareRuns', () => {
  it('reports the change per metric and the bottlenecks that were resolved', () => {
    const c = compareRuns(overloadedRun(), run({ id: 'run-2' }));
    expect(c.successRate).toEqual({ before: 0.2, after: 1, change: 0.8 });
    expect(c.failedRps.change).toBe(-240);
    expect(c.resolved).toEqual(['s1']);
    expect(c.introduced).toEqual([]);
    expect(c.sameScenario && c.sameLoad).toBe(true);
  });

  it('reports newly introduced bottlenecks and ignores near-capacity warnings', () => {
    const near = run({}, { bottlenecks: [{ component_id: 'd1', component_type: 'sql_database', kind: 'near_capacity', utilization: 0.9, offered_rps: 1, capacity_rps: 1, lost_rps: 0, loss_cause: null, primary: false }] });
    const c = compareRuns(near, overloadedRun());
    expect(c.introduced).toEqual(['s1']);
    expect(c.resolved).toEqual([]);
  });

  it('flags runs that are not directly comparable', () => {
    const other = run({ scenario: { slug: 'traffic-spike', version: 1, requests_per_second: 3000, failed_components: [] } });
    const c = compareRuns(run(), other);
    expect(c.sameScenario).toBe(false);
    expect(c.sameLoad).toBe(false);
  });

  it('formats fractions as percentages', () => {
    expect(percent(0.2)).toBe('20%');
    expect(percent(0.6667)).toBe('66.7%');
  });
});

describe('componentLabels', () => {
  it('numbers only types that appear more than once', () => {
    const comps = [
      { id: 'a', type: 'api_server' }, { id: 'b', type: 'api_server' }, { id: 'c', type: 'sql_database' },
    ] as never;
    const labels = componentLabels(comps, (t) => t.toUpperCase());
    expect([labels.get('a'), labels.get('b'), labels.get('c')]).toEqual(['API_SERVER 1', 'API_SERVER 2', 'SQL_DATABASE']);
  });
});
