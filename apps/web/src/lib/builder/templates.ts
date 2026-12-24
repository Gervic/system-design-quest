import type { ArchitectureGraph } from './types';

/**
 * Level 1 — Guided Building: the learner receives a partially assembled architecture and
 * completes it. Keyed by mission slug.
 */
export const GUIDED_START: Record<string, ArchitectureGraph> = {
  // Mission 1: a client and a server with nothing between them. The learner adds the internet and DNS
  // and draws the route a request takes.
  'how-internet-works': {
    schema_version: '1.0',
    nodes: [
      { id: 'browser_1', type: 'browser', position: { x: 40, y: 100 }, config: {} },
      { id: 'server_1', type: 'server', position: { x: 600, y: 100 }, config: { capacity_rps: 1000 } },
    ],
    edges: [],
  },
  // Mission 5: a balanced app with two servers. It looks fine until one server fails and the other
  // cannot take the whole load: the learner finds out how much spare capacity redundancy needs.
  'never-go-down': {
    schema_version: '1.0',
    nodes: [
      { id: 'browser_1', type: 'browser', position: { x: 40, y: 140 }, config: {} },
      { id: 'load_balancer_1', type: 'load_balancer', position: { x: 260, y: 140 }, config: {} },
      { id: 'api_server_1', type: 'api_server', position: { x: 500, y: 60 }, config: { capacity_rps: 1000 } },
      { id: 'api_server_2', type: 'api_server', position: { x: 500, y: 220 }, config: { capacity_rps: 1000 } },
      { id: 'sql_database_1', type: 'sql_database', position: { x: 760, y: 140 }, config: { capacity_qps: 5000 } },
    ],
    edges: [
      { id: 'edge_1', source: 'browser_1', target: 'load_balancer_1' },
      { id: 'edge_2', source: 'load_balancer_1', target: 'api_server_1' },
      { id: 'edge_3', source: 'load_balancer_1', target: 'api_server_2' },
      { id: 'edge_4', source: 'api_server_1', target: 'sql_database_1' },
      { id: 'edge_5', source: 'api_server_2', target: 'sql_database_1' },
    ],
  },
  // Mission 4: the scaled-out app from Mission 3, with a database of the default (small) size.
  // The learner finds the database is the bottleneck and puts a cache in front of it.
  'make-it-faster': {
    schema_version: '1.0',
    nodes: [
      { id: 'browser_1', type: 'browser', position: { x: 40, y: 140 }, config: {} },
      { id: 'load_balancer_1', type: 'load_balancer', position: { x: 260, y: 140 }, config: {} },
      { id: 'api_server_1', type: 'api_server', position: { x: 500, y: 60 }, config: { capacity_rps: 1000 } },
      { id: 'api_server_2', type: 'api_server', position: { x: 500, y: 220 }, config: { capacity_rps: 1000 } },
      { id: 'sql_database_1', type: 'sql_database', position: { x: 760, y: 140 }, config: { capacity_qps: 500 } },
    ],
    edges: [
      { id: 'edge_1', source: 'browser_1', target: 'load_balancer_1' },
      { id: 'edge_2', source: 'load_balancer_1', target: 'api_server_1' },
      { id: 'edge_3', source: 'load_balancer_1', target: 'api_server_2' },
      { id: 'edge_4', source: 'api_server_1', target: 'sql_database_1' },
      { id: 'edge_5', source: 'api_server_2', target: 'sql_database_1' },
    ],
  },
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
