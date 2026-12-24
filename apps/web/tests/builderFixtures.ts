import type { CatalogComponent, ProjectDetail } from '@/lib/builder/types';

export const catalog: CatalogComponent[] = [
  { type: 'browser', category: 'client', simulated: true, connects_to: ['api_server'], config: [] },
  {
    type: 'api_server', category: 'application', simulated: true, connects_to: ['sql_database'],
    config: [{ name: 'capacity_rps', kind: 'int', unit: 'requests/second', default: 1000, minimum: 1, maximum: 1000000, choices: [] }],
  },
  {
    type: 'load_balancer', category: 'infrastructure', simulated: true, connects_to: ['api_server'],
    config: [{ name: 'algorithm', kind: 'enum', unit: null, default: 'round_robin', minimum: null, maximum: null, choices: ['round_robin', 'least_connections'] }],
  },
  { type: 'sql_database', category: 'storage', simulated: true, connects_to: [], config: [] },
  { type: 'message_queue', category: 'messaging', simulated: false, connects_to: [], config: [] },
];

export const project = (over: Partial<ProjectDetail> = {}): ProjectDetail => ({
  id: 'p1',
  title: 'My architecture',
  description: null,
  mission_id: 'm1',
  version_number: 1,
  updated_at: '2026-12-24T00:00:00',
  created_at: '2026-12-24T00:00:00',
  architecture: {
    schema_version: '1.0',
    nodes: [
      { id: 'browser_1', type: 'browser', position: { x: 0, y: 0 }, config: {} },
      { id: 'api_server_1', type: 'api_server', position: { x: 200, y: 0 }, config: { capacity_rps: 1000 } },
    ],
    edges: [{ id: 'edge_1', source: 'browser_1', target: 'api_server_1' }],
  },
  issues: [],
  mission_checks: [
    { rule: 'has_client', met: true },
    { rule: 'has_database', met: false },
  ],
  ...over,
});
