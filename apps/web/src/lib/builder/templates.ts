import type { ArchitectureGraph } from './types';

/**
 * Level 1 — Guided Building: the learner receives a partially assembled architecture and
 * completes it. Keyed by mission slug.
 */
export const GUIDED_START: Record<string, ArchitectureGraph> = {
  'build-first-app': {
    schema_version: '1.0',
    nodes: [
      { id: 'browser_1', type: 'browser', position: { x: 40, y: 80 }, config: {} },
      { id: 'api_server_1', type: 'api_server', position: { x: 300, y: 80 }, config: { capacity_rps: 1000 } },
    ],
    edges: [{ id: 'edge_1', source: 'browser_1', target: 'api_server_1' }],
  },
};
