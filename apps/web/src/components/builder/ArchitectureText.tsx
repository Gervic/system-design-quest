'use client';

import { useTranslations } from 'next-intl';
import { describeGraph } from '@/lib/builder/graph';
import type { ArchitectureGraph } from '@/lib/builder/types';

/** Text alternative to the diagram, so the architecture is available without seeing the canvas. */
export function ArchitectureText({ graph }: { graph: ArchitectureGraph }) {
  const t = useTranslations('builder.text');
  const tc = useTranslations('builder.components');
  const { nodes, connections } = describeGraph(graph);
  const label = (type: string, id: string) => `${tc.has(`${type}.name`) ? tc(`${type}.name`) : type} (${id})`;
  return (
    <section aria-labelledby="text-title" className="space-y-2">
      <h2 id="text-title" className="font-semibold">
        {t('title')}
      </h2>
      <h3 className="text-sm font-medium">{t('components')}</h3>
      {nodes.length === 0 ? (
        <p className="text-sm text-slate-700">{t('none')}</p>
      ) : (
        <ul className="list-disc pl-5 text-sm">
          {nodes.map((n) => (
            <li key={n.id}>{label(n.type, n.id)}</li>
          ))}
        </ul>
      )}
      <h3 className="text-sm font-medium">{t('connections')}</h3>
      {connections.length === 0 ? (
        <p className="text-sm text-slate-700">{t('noConnections')}</p>
      ) : (
        <ul className="list-disc pl-5 text-sm">
          {connections.map((c) => (
            <li key={c.id}>{t('connects', { source: label(c.source.type, c.source.id), target: label(c.target.type, c.target.id) })}</li>
          ))}
        </ul>
      )}
    </section>
  );
}
