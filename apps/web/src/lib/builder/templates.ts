import type { ArchitectureGraph } from './types';

/**
 * Level 1 — Guided Building: the learner receives a partially assembled architecture and
 * completes it. Keyed by mission slug.
 */
export const GUIDED_START: Record<string, ArchitectureGraph> = {
  // Mission 3: one server behind nothing. The database is already sized for the traffic, so the
  // learner's job is to scale the application tier out behind a load balancer.
  'handle-traffic': {
    schema_version: '1.0',
    nodes: [
      { id: 'browser_1', type: 'browser', position: { x: 40, y: 120 }, config: {} },
      { id: 'api_server_1', type: 'api_server', position: { x: 300, y: 120 }, config: { capacity_rps: 1000 } },
      { id: 'sql_database_1', type: 'sql_database', position: { x: 560, y: 120 }, config: { capacity_qps: 5000 } },
    ],
    edges: [
      { id: 'edge_1', source: 'browser_1', target: 'api_server_1' },
      { id: 'edge_2', source: 'api_server_1', target: 'sql_database_1' },
    ],
  },
  'build-first-app': {
    schema_version: '1.0',
    nodes: [
      { id: 'browser_1', type: 'browser', position: { x: 40, y: 80 }, config: {} },
      { id: 'api_server_1', type: 'api_server', position: { x: 300, y: 80 }, config: { capacity_rps: 1000 } },
    ],
    edges: [{ id: 'edge_1', source: 'browser_1', target: 'api_server_1' }],
  },
};
