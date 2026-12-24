'use client';

import {
  Background, Controls, Handle, MarkerType, Position, ReactFlow,
  type Connection, type Edge, type EdgeChange, type Node, type NodeChange, type NodeProps,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { useTranslations } from 'next-intl';
import { useCallback, useMemo } from 'react';
import { checkConnection } from '@/lib/builder/graph';
import type { ArchitectureGraph, CatalogComponent } from '@/lib/builder/types';

type NodeData = { label: string; type: string; simulated: boolean; hasOutgoing: boolean; hasIncoming: boolean };
type ComponentNode = Node<NodeData, 'component'>;

function ComponentNodeView({ data, selected }: NodeProps<ComponentNode>) {
  const t = useTranslations('builder');
  return (
    <div
      className={`min-w-[140px] rounded-md border-2 bg-white px-3 py-2 text-center text-sm shadow-sm ${
        selected ? 'border-brand ring-2 ring-brand' : 'border-slate-400'
      } ${data.simulated ? '' : 'border-dashed'}`}
    >
      {data.hasIncoming && <Handle type="target" position={Position.Left} />}
      <p className="font-semibold">{data.label}</p>
      {!data.simulated && <p className="text-xs text-slate-600">{t('palette.visualOnly')}</p>}
      {data.hasOutgoing && <Handle type="source" position={Position.Right} />}
    </div>
  );
}

const nodeTypes = { component: ComponentNodeView };

type Props = {
  graph: ArchitectureGraph;
  catalog: CatalogComponent[];
  names: Record<string, string>;
  selectedId: string | null;
  onSelect: (id: string | null) => void;
  onMove: (id: string, x: number, y: number) => void;
  onConnect: (source: string, target: string) => void;
  onDeleteNodes: (ids: string[]) => void;
  onDeleteEdges: (ids: string[]) => void;
};

/** Visual layer only. The architecture document stays the source of truth; React Flow never owns it. */
export function Canvas({ graph, catalog, names, selectedId, onSelect, onMove, onConnect, onDeleteNodes, onDeleteEdges }: Props) {
  const t = useTranslations('builder');
  const specs = useMemo(() => new Map(catalog.map((c) => [c.type, c])), [catalog]);

  const nodes = useMemo<ComponentNode[]>(
    () =>
      graph.nodes.map((n) => {
        const spec = specs.get(n.type);
        return {
          id: n.id,
          type: 'component',
          position: n.position,
          selected: n.id === selectedId,
          ariaLabel: names[n.type] ?? n.type,
          data: {
            label: names[n.type] ?? n.type,
            type: n.type,
            simulated: spec?.simulated ?? true,
            hasOutgoing: (spec?.connects_to.length ?? 0) > 0,
            hasIncoming: catalog.some((c) => c.connects_to.includes(n.type)),
          },
        };
      }),
    [graph.nodes, specs, names, selectedId, catalog],
  );

  const edges = useMemo<Edge[]>(
    () =>
      graph.edges.map((e) => ({
        id: e.id, source: e.source, target: e.target,
        markerEnd: { type: MarkerType.ArrowClosed },
        ariaLabel: `${names[graph.nodes.find((n) => n.id === e.source)?.type ?? ''] ?? ''} → ${names[graph.nodes.find((n) => n.id === e.target)?.type ?? ''] ?? ''}`,
      })),
    [graph.edges, graph.nodes, names],
  );

  const onNodesChange = useCallback(
    (changes: NodeChange<ComponentNode>[]) => {
      const removed: string[] = [];
      for (const c of changes) {
        if (c.type === 'position' && c.position) onMove(c.id, c.position.x, c.position.y);
        else if (c.type === 'remove') removed.push(c.id);
        else if (c.type === 'select' && c.selected) onSelect(c.id);
      }
      if (removed.length) onDeleteNodes(removed);
    },
    [onMove, onSelect, onDeleteNodes],
  );

  const onEdgesChange = useCallback(
    (changes: EdgeChange[]) => {
      const removed = changes.flatMap((c) => (c.type === 'remove' ? [c.id] : []));
      if (removed.length) onDeleteEdges(removed);
    },
    [onDeleteEdges],
  );

  const isValidConnection = useCallback(
    (c: Connection | Edge) => checkConnection(graph, catalog, c.source, c.target).ok,
    [graph, catalog],
  );

  return (
    <div role="group" aria-label={t('canvas.label')} className="h-[480px] w-full rounded-md border border-slate-300 bg-white">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={(c) => onConnect(c.source, c.target)}
        isValidConnection={isValidConnection}
        onPaneClick={() => onSelect(null)}
        deleteKeyCode={['Backspace', 'Delete']}
        fitView
        fitViewOptions={{ maxZoom: 1 }}
        proOptions={{ hideAttribution: true }}
      >
        <Background />
        <Controls />
      </ReactFlow>
    </div>
  );
}
