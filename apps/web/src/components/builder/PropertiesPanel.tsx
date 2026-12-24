'use client';

import { useTranslations } from 'next-intl';
import { useState } from 'react';
import { validTargets } from '@/lib/builder/graph';
import type { ArchitectureGraph, CatalogComponent, ConfigFieldSpec, ConfigValue, GraphNode } from '@/lib/builder/types';

type Props = {
  graph: ArchitectureGraph;
  catalog: CatalogComponent[];
  node: GraphNode | null;
  onConfig: (nodeId: string, name: string, value: ConfigValue) => void;
  onConnect: (source: string, target: string) => void;
  onDelete: (nodeId: string) => void;
  /** Removes one connection (the keyboard alternative to selecting an edge on the canvas). */
  onDisconnect: (edgeId: string) => void;
};

const unitKey = (unit: string) => unit.toLowerCase().replace(/[^a-z]+/g, '_');
const input =
  'block w-full rounded-md border border-slate-400 bg-white px-3 py-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand';

function ConfigField({ id, spec, value, onChange }: { id: string; spec: ConfigFieldSpec; value: ConfigValue | undefined; onChange: (v: ConfigValue) => void }) {
  const t = useTranslations('builder');
  // A local draft lets the learner clear or retype a number without the field fighting back.
  const [draft, setDraft] = useState(String(value ?? spec.default));
  const label = t.has(`config.${spec.name}`) ? t(`config.${spec.name}`) : spec.name;
  const unit = spec.unit && t.has(`units.${unitKey(spec.unit)}`) ? t(`units.${unitKey(spec.unit)}`) : spec.unit;

  if (spec.kind === 'enum') {
    return (
      <div className="space-y-1">
        <label htmlFor={id} className="block text-sm font-medium">
          {label}
        </label>
        <select id={id} value={String(value ?? spec.default)} onChange={(e) => onChange(e.target.value)} className={input}>
          {spec.choices.map((c) => (
            <option key={c} value={c}>
              {t.has(`choices.${c}`) ? t(`choices.${c}`) : c}
            </option>
          ))}
        </select>
      </div>
    );
  }
  return (
    <div className="space-y-1">
      <label htmlFor={id} className="block text-sm font-medium">
        {label}
        {unit && <span className="ml-1 font-normal text-slate-600">({unit})</span>}
      </label>
      <input
        id={id}
        type="number"
        inputMode="decimal"
        value={draft}
        min={spec.minimum ?? undefined}
        max={spec.maximum ?? undefined}
        step={spec.kind === 'int' ? 1 : 'any'}
        onChange={(e) => {
          setDraft(e.target.value);
          const n = Number(e.target.value);
          if (e.target.value.trim() !== '' && Number.isFinite(n)) onChange(n);
        }}
        className={input}
      />
    </div>
  );
}

export function PropertiesPanel({ graph, catalog, node, onConfig, onConnect, onDelete, onDisconnect }: Props) {
  const t = useTranslations('builder');
  const tc = useTranslations('builder.components');
  const [target, setTarget] = useState('');

  if (!node) {
    return (
      <section aria-labelledby="props-title" className="space-y-2">
        <h2 id="props-title" className="font-semibold">
          {t('properties.title')}
        </h2>
        <p className="text-sm text-slate-700">{t('properties.none')}</p>
      </section>
    );
  }
  const spec = catalog.find((c) => c.type === node.type);
  const targets = validTargets(graph, catalog, node.id);
  const nodeById = new Map(graph.nodes.map((n) => [n.id, n]));
  const label = (id: string) => {
    const n = nodeById.get(id);
    return n ? `${tc(`${n.type}.name`)} (${n.id})` : id;
  };
  const connections = graph.edges.filter((e) => e.source === node.id || e.target === node.id);

  return (
    // Re-mounting per node resets the draft inputs and the connect selector.
    <section key={node.id} aria-labelledby="props-title" className="space-y-4">
      <h2 id="props-title" className="font-semibold">
        {t('properties.title')}: {tc(`${node.type}.name`)}
      </h2>
      <p className="text-sm text-slate-700">{tc(`${node.type}.description`)}</p>
      {spec && !spec.simulated && <p className="text-sm font-medium text-slate-800">{t('palette.visualOnly')}</p>}

      {spec && spec.config.length > 0 ? (
        spec.config.map((f) => (
          <ConfigField
            key={f.name}
            id={`cfg-${node.id}-${f.name}`}
            spec={f}
            value={node.config[f.name]}
            onChange={(v) => onConfig(node.id, f.name, v)}
          />
        ))
      ) : (
        <p className="text-sm text-slate-700">{t('properties.noConfig')}</p>
      )}

      <div className="space-y-2 border-t border-slate-200 pt-3">
        <label htmlFor={`connect-${node.id}`} className="block text-sm font-medium">
          {t('properties.connectTo')}
        </label>
        {targets.length === 0 ? (
          <p className="text-sm text-slate-700">{t('properties.noTargets')}</p>
        ) : (
          <>
            <select id={`connect-${node.id}`} value={target} onChange={(e) => setTarget(e.target.value)} className={input}>
              <option value="">{t('properties.connectPlaceholder')}</option>
              {targets.map((n) => (
                <option key={n.id} value={n.id}>
                  {tc(`${n.type}.name`)} ({n.id})
                </option>
              ))}
            </select>
            <button
              type="button"
              disabled={!target}
              onClick={() => {
                onConnect(node.id, target);
                setTarget('');
              }}
              className="rounded-md border border-slate-400 px-3 py-2 text-sm font-medium hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:opacity-60"
            >
              {t('properties.connect')}
            </button>
          </>
        )}
      </div>

      {connections.length > 0 && (
        <div className="space-y-2 border-t border-slate-200 pt-3">
          <h3 className="text-sm font-medium">{t('properties.connections')}</h3>
          <ul className="space-y-2">
            {connections.map((e) => (
              <li key={e.id} className="flex items-center justify-between gap-2 text-sm">
                <span>{t('text.connects', { source: label(e.source), target: label(e.target) })}</span>
                <button
                  type="button"
                  onClick={() => onDisconnect(e.id)}
                  aria-label={t('properties.removeConnection', { source: label(e.source), target: label(e.target) })}
                  className="rounded-md border border-slate-400 px-2 py-1 font-medium hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
                >
                  {t('properties.remove')}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}

      <button
        type="button"
        onClick={() => onDelete(node.id)}
        className="rounded-md border border-red-700 px-3 py-2 text-sm font-medium text-red-800 hover:bg-red-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
      >
        {t('properties.delete')}
      </button>
    </section>
  );
}
