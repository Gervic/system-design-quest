import {
  addNode, checkConnection, connect, describeGraph, EMPTY_GRAPH, moveNode, nextId, removeEdges, removeNodes,
  setConfig, validTargets,
} from '@/lib/builder/graph';
import { GUIDED_START } from '@/lib/builder/templates';
import type { CatalogComponent } from '@/lib/builder/types';

const catalog: CatalogComponent[] = [
  { type: 'browser', category: 'client', simulated: true, connects_to: ['api_server'], config: [] },
  {
    type: 'api_server', category: 'application', simulated: true, connects_to: ['sql_database', 'api_server'],
    config: [{ name: 'capacity_rps', kind: 'int', unit: 'requests/second', default: 1000, minimum: 1, maximum: 1e6, choices: [] }],
  },
  { type: 'sql_database', category: 'storage', simulated: true, connects_to: [], config: [] },
];
const spec = (type: string) => catalog.find((c) => c.type === type)!;

describe('graph operations', () => {
  it('adds nodes with stable unique ids, default config and non-overlapping positions', () => {
    let g = EMPTY_GRAPH;
    const ids: string[] = [];
    for (const t of ['api_server', 'api_server', 'browser']) {
      const r = addNode(g, spec(t));
      g = r.graph;
      ids.push(r.id);
    }
    expect(ids).toEqual(['api_server_1', 'api_server_2', 'browser_1']);
    expect(g.nodes[0].config).toEqual({ capacity_rps: 1000 });
    expect(new Set(g.nodes.map((n) => `${n.position.x}:${n.position.y}`)).size).toBe(3);
    expect(EMPTY_GRAPH.nodes).toHaveLength(0); // never mutates its input
  });

  it('does not drop a new node on top of nodes that are not on the grid', () => {
    const g = GUIDED_START['build-first-app']; // nodes at (40,80) and (300,80)
    const added = addNode(g, spec('sql_database')).graph.nodes.at(-1)!;
    for (const n of g.nodes) {
      const overlapping = Math.abs(n.position.x - added.position.x) < 180 && Math.abs(n.position.y - added.position.y) < 80;
      expect(overlapping).toBe(false);
    }
  });

  it('fills the smallest free id', () => {
    expect(nextId('edge', ['edge_1', 'edge_3'])).toBe('edge_2');
  });

  it('moves nodes and edits config immutably', () => {
    const g = addNode(EMPTY_GRAPH, spec('api_server')).graph;
    const moved = moveNode(g, 'api_server_1', 5, 6);
    const edited = setConfig(moved, 'api_server_1', 'capacity_rps', 2500);
    expect(edited.nodes[0].position).toEqual({ x: 5, y: 6 });
    expect(edited.nodes[0].config.capacity_rps).toBe(2500);
    expect(g.nodes[0].config.capacity_rps).toBe(1000);
  });

  it('removing a node removes its connections', () => {
    const g = GUIDED_START['build-first-app'];
    const without = removeNodes(g, ['api_server_1']);
    expect(without.nodes.map((n) => n.id)).toEqual(['browser_1']);
    expect(without.edges).toEqual([]);
    expect(removeEdges(g, ['edge_1']).edges).toEqual([]);
  });
});

describe('connection checks (same catalog as the backend)', () => {
  const g = GUIDED_START['build-first-app'];
  const withDb = addNode(g, spec('sql_database')).graph;

  it('accepts an allowed new connection', () => {
    expect(checkConnection(withDb, catalog, 'api_server_1', 'sql_database_1')).toEqual({ ok: true });
  });

  it.each([
    ['browser_1', 'sql_database_1', 'not_allowed'],
    ['sql_database_1', 'api_server_1', 'not_allowed'],
    ['api_server_1', 'api_server_1', 'self_loop'],
    ['browser_1', 'api_server_1', 'duplicate'],
    ['browser_1', 'ghost', 'unknown_node'],
  ] as const)('rejects %s -> %s (%s)', (s, t, reason) => {
    expect(checkConnection(withDb, catalog, s, t)).toEqual({ ok: false, reason });
  });

  it('lists only valid targets for the keyboard-friendly connect control', () => {
    expect(validTargets(withDb, catalog, 'api_server_1').map((n) => n.id)).toEqual(['sql_database_1']);
    expect(validTargets(withDb, catalog, 'sql_database_1')).toEqual([]);
  });

  it('connects with a fresh edge id', () => {
    const connected = connect(withDb, 'api_server_1', 'sql_database_1');
    expect(connected.edges.map((e) => e.id)).toEqual(['edge_1', 'edge_2']);
  });
});

describe('describeGraph', () => {
  it('resolves connections to nodes and skips dangling ones', () => {
    const g = { ...GUIDED_START['build-first-app'], edges: [{ id: 'a', source: 'browser_1', target: 'api_server_1' }, { id: 'b', source: 'x', target: 'y' }] };
    const d = describeGraph(g);
    expect(d.nodes).toHaveLength(2);
    expect(d.connections.map((c) => [c.source.type, c.target.type])).toEqual([['browser', 'api_server']]);
  });
});

describe('guided start for Mission 3', () => {
  const g = GUIDED_START['handle-traffic'];

  it('starts with one server and a database that is already sized for the traffic', () => {
    const byId = Object.fromEntries(g.nodes.map((n) => [n.id, n]));
    expect(g.nodes.map((n) => n.type).sort()).toEqual(['api_server', 'browser', 'sql_database']);
    expect(byId.sql_database_1.config.capacity_qps).toBe(5000);
    expect(g.edges.map((e) => `${e.source}>${e.target}`)).toEqual(['browser_1>api_server_1', 'api_server_1>sql_database_1']);
  });

  it('has unique ids and only references existing nodes', () => {
    const ids = new Set(g.nodes.map((n) => n.id));
    expect(ids.size).toBe(g.nodes.length);
    expect(new Set(g.edges.map((e) => e.id)).size).toBe(g.edges.length);
    for (const e of g.edges) expect([ids.has(e.source), ids.has(e.target)]).toEqual([true, true]);
  });
});

describe('guided start for Mission 4', () => {
  const g = GUIDED_START['make-it-faster'];

  it('starts with a scaled-out app whose database is the default (small) size and has no cache', () => {
    const byId = Object.fromEntries(g.nodes.map((n) => [n.id, n]));
    expect(g.nodes.filter((n) => n.type === 'api_server')).toHaveLength(2);
    expect(g.nodes.some((n) => n.type === 'cache')).toBe(false);
    expect(byId.sql_database_1.config.capacity_qps).toBe(500);
    expect(g.edges.filter((e) => e.source === 'load_balancer_1')).toHaveLength(2);
  });

  it('has unique ids and only references existing nodes', () => {
    const ids = new Set(g.nodes.map((n) => n.id));
    expect(ids.size).toBe(g.nodes.length);
    expect(new Set(g.edges.map((e) => e.id)).size).toBe(g.edges.length);
    for (const e of g.edges) expect([ids.has(e.source), ids.has(e.target)]).toEqual([true, true]);
  });
});

describe('guided start for Mission 5', () => {
  const g = GUIDED_START['never-go-down'];

  it('starts balanced with two servers, so that one failure leaves too little capacity', () => {
    const servers = g.nodes.filter((n) => n.type === 'api_server');
    expect(servers).toHaveLength(2);
    expect(servers.every((n) => n.config.capacity_rps === 1000)).toBe(true);
    expect(g.edges.filter((e) => e.source === 'load_balancer_1')).toHaveLength(2);
  });

  it('has unique ids and only references existing nodes', () => {
    const ids = new Set(g.nodes.map((n) => n.id));
    expect(ids.size).toBe(g.nodes.length);
    expect(new Set(g.edges.map((e) => e.id)).size).toBe(g.edges.length);
    for (const e of g.edges) expect([ids.has(e.source), ids.has(e.target)]).toEqual([true, true]);
  });
});

describe('guided start for Mission 1', () => {
  const g = GUIDED_START['how-internet-works'];

  it('starts with an unconnected client and server, to be joined through the internet and DNS', () => {
    expect(g.nodes.map((n) => n.type).sort()).toEqual(['browser', 'server']);
    expect(g.edges).toEqual([]);
    expect(new Set(g.nodes.map((n) => n.id)).size).toBe(g.nodes.length);
  });
});
