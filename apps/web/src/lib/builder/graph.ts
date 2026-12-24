import type { ArchitectureGraph, CatalogComponent, ConfigValue, GraphEdge, GraphNode } from './types';

export const EMPTY_GRAPH: ArchitectureGraph = { schema_version: '1.0', nodes: [], edges: [] };

/** Smallest "<type>_<n>" id not yet used (ids are stable and never reused within a document). */
export function nextId(prefix: string, taken: Iterable<string>): string {
  const used = new Set(taken);
  let n = 1;
  while (used.has(`${prefix}_${n}`)) n += 1;
  return `${prefix}_${n}`;
}

export function defaultConfig(component: CatalogComponent): Record<string, ConfigValue> {
  return Object.fromEntries(component.config.map((f) => [f.name, f.default]));
}

/** Places new nodes on a loose grid, skipping any slot that would visually overlap an existing node. */
function freePosition(nodes: GraphNode[]) {
  const COLS = 4;
  const STEP_X = 220;
  const STEP_Y = 130;
  const NODE_W = 180; // generous footprint of a rendered node
  const NODE_H = 80;
  const overlaps = (x: number, y: number) =>
    nodes.some((n) => Math.abs(n.position.x - x) < NODE_W && Math.abs(n.position.y - y) < NODE_H);
  for (let i = 0; ; i += 1) {
    const x = 40 + (i % COLS) * STEP_X;
    const y = 40 + Math.floor(i / COLS) * STEP_Y;
    if (!overlaps(x, y)) return { x, y };
  }
}

export function addNode(graph: ArchitectureGraph, component: CatalogComponent): { graph: ArchitectureGraph; id: string } {
  const id = nextId(component.type, graph.nodes.map((n) => n.id));
  const node: GraphNode = { id, type: component.type, position: freePosition(graph.nodes), config: defaultConfig(component) };
  return { graph: { ...graph, nodes: [...graph.nodes, node] }, id };
}

export function moveNode(graph: ArchitectureGraph, id: string, x: number, y: number): ArchitectureGraph {
  return { ...graph, nodes: graph.nodes.map((n) => (n.id === id ? { ...n, position: { x, y } } : n)) };
}

export function setConfig(graph: ArchitectureGraph, id: string, name: string, value: ConfigValue): ArchitectureGraph {
  return {
    ...graph,
    nodes: graph.nodes.map((n) => (n.id === id ? { ...n, config: { ...n.config, [name]: value } } : n)),
  };
}

export function removeNodes(graph: ArchitectureGraph, ids: string[]): ArchitectureGraph {
  const gone = new Set(ids);
  return {
    ...graph,
    nodes: graph.nodes.filter((n) => !gone.has(n.id)),
    edges: graph.edges.filter((e) => !gone.has(e.source) && !gone.has(e.target)),
  };
}

export function removeEdges(graph: ArchitectureGraph, ids: string[]): ArchitectureGraph {
  const gone = new Set(ids);
  return { ...graph, edges: graph.edges.filter((e) => !gone.has(e.id)) };
}

export type ConnectionCheck = { ok: true } | { ok: false; reason: 'unknown_node' | 'self_loop' | 'duplicate' | 'not_allowed' };

/**
 * UX guidance only: lets the canvas refuse an impossible link immediately. The backend validates
 * the same rules (from the same catalog) and remains authoritative.
 */
export function checkConnection(
  graph: ArchitectureGraph,
  catalog: CatalogComponent[],
  sourceId: string,
  targetId: string,
): ConnectionCheck {
  const source = graph.nodes.find((n) => n.id === sourceId);
  const target = graph.nodes.find((n) => n.id === targetId);
  if (!source || !target) return { ok: false, reason: 'unknown_node' };
  if (sourceId === targetId) return { ok: false, reason: 'self_loop' };
  if (graph.edges.some((e) => e.source === sourceId && e.target === targetId)) return { ok: false, reason: 'duplicate' };
  const spec = catalog.find((c) => c.type === source.type);
  if (!spec || !spec.connects_to.includes(target.type)) return { ok: false, reason: 'not_allowed' };
  return { ok: true };
}

export function connect(graph: ArchitectureGraph, sourceId: string, targetId: string): ArchitectureGraph {
  const edge: GraphEdge = { id: nextId('edge', graph.edges.map((e) => e.id)), source: sourceId, target: targetId };
  return { ...graph, edges: [...graph.edges, edge] };
}

/** Nodes that `sourceId` could still connect to — powers the keyboard-friendly "connect to" control. */
export function validTargets(graph: ArchitectureGraph, catalog: CatalogComponent[], sourceId: string): GraphNode[] {
  return graph.nodes.filter((n) => checkConnection(graph, catalog, sourceId, n.id).ok);
}

/** Structured, text-only description of the diagram (accessible alternative to the canvas). */
export function describeGraph(graph: ArchitectureGraph) {
  const byId = new Map(graph.nodes.map((n) => [n.id, n]));
  return {
    nodes: graph.nodes,
    connections: graph.edges.flatMap((e) => {
      const source = byId.get(e.source);
      const target = byId.get(e.target);
      return source && target ? [{ id: e.id, source, target }] : [];
    }),
  };
}
