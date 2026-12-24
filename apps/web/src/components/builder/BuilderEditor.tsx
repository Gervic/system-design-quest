'use client';

import { useTranslations } from 'next-intl';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ArchitectureText } from '@/components/builder/ArchitectureText';
import { Canvas } from '@/components/builder/Canvas';
import { FeedbackPanel } from '@/components/builder/FeedbackPanel';
import { Palette } from '@/components/builder/Palette';
import { PropertiesPanel } from '@/components/builder/PropertiesPanel';
import { FormAlert } from '@/components/FormAlert';
import { Link, useRouter } from '@/i18n/routing';
import { saveProject, validateGraph } from '@/lib/builder/client';
import {
  addNode, checkConnection, connect, moveNode, removeEdges, removeNodes, setConfig,
} from '@/lib/builder/graph';
import type { CatalogComponent, ConfigValue, Issue, MissionCheck, ProjectDetail } from '@/lib/builder/types';

const VALIDATE_DELAY_MS = 600;

type SaveState = 'saved' | 'unsaved' | 'saving';

export function BuilderEditor({ project, catalog }: { project: ProjectDetail; catalog: CatalogComponent[] }) {
  const t = useTranslations('builder');
  const tc = useTranslations('builder.components');
  const router = useRouter();

  const [graph, setGraph] = useState(project.architecture);
  const [savedJson, setSavedJson] = useState(() => JSON.stringify(project.architecture));
  const [version, setVersion] = useState(project.version_number);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string>();
  const [issues, setIssues] = useState<Issue[]>(project.issues);
  const [checks, setChecks] = useState<MissionCheck[]>(project.mission_checks);
  const [checking, setChecking] = useState(false);
  const [unavailable, setUnavailable] = useState(false);

  const names = useMemo(() => Object.fromEntries(catalog.map((c) => [c.type, tc(`${c.type}.name`)])), [catalog, tc]);
  const dirty = JSON.stringify(graph) !== savedJson;
  const saveState: SaveState = saving ? 'saving' : dirty ? 'unsaved' : 'saved';
  const selected = graph.nodes.find((n) => n.id === selectedId) ?? null;

  // Authoritative feedback comes from the backend, debounced while the learner edits.
  const latest = useRef(0);
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      return;
    }
    const ticket = ++latest.current;
    setChecking(true);
    const timer = setTimeout(async () => {
      const result = await validateGraph(graph, project.mission_id);
      if (ticket !== latest.current) return; // a newer edit superseded this answer
      setChecking(false);
      if (result.ok) {
        setUnavailable(false);
        setIssues(result.data.issues);
        setChecks(result.data.mission_checks);
      } else if (result.code === 'unauthorized') {
        router.push('/login');
      } else {
        setUnavailable(true);
      }
    }, VALIDATE_DELAY_MS);
    return () => clearTimeout(timer);
  }, [graph, project.mission_id, router]);

  useEffect(() => {
    if (!dirty) return;
    const warn = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [dirty]);

  const onAdd = useCallback((component: CatalogComponent) => {
    setGraph((g) => {
      const r = addNode(g, component);
      setSelectedId(r.id);
      return r.graph;
    });
    setMessage(undefined);
  }, []);

  const onConnect = useCallback(
    (source: string, target: string) => {
      const check = checkConnection(graph, catalog, source, target);
      if (!check.ok) {
        const type = (id: string) => graph.nodes.find((n) => n.id === id)?.type ?? '';
        setMessage(t(`connectionRejected.${check.reason}`, { source: names[type(source)] ?? '', target: names[type(target)] ?? '' }));
        return;
      }
      setMessage(undefined);
      setGraph((g) => connect(g, source, target));
    },
    [graph, catalog, names, t],
  );

  const onDeleteNodes = useCallback((ids: string[]) => {
    setGraph((g) => removeNodes(g, ids));
    setSelectedId((s) => (s && ids.includes(s) ? null : s));
  }, []);

  async function onSave() {
    if (saving || !dirty) return;
    setSaving(true);
    setMessage(undefined);
    const snapshot = graph;
    const result = await saveProject(project.id, snapshot);
    setSaving(false);
    if (result.ok) {
      setSavedJson(JSON.stringify(snapshot));
      setVersion(result.data.version_number);
      setIssues(result.data.issues);
      setChecks(result.data.mission_checks);
      return;
    }
    if (result.code === 'unauthorized') router.push('/login');
    else if (result.code === 'invalid') {
      setMessage(t('save.invalid'));
      if (result.issues) setIssues(result.issues);
    } else setMessage(t('save.error'));
  }

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link href="/builder" className="text-sm font-medium text-brand underline">
            <span aria-hidden="true">← </span>
            {t('back')}
          </Link>
          <h1 className="text-2xl font-bold">{project.title}</h1>
          <p className="text-sm text-slate-600">{t('version', { n: version })}</p>
        </div>
        <div className="flex items-center gap-3">
          <Link
            href={`/builder/${project.id}/simulate`}
            className="rounded-md border border-brand px-4 py-2 font-semibold text-brand hover:bg-indigo-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2"
          >
            {t('simulate')}
          </Link>
          <p role="status" className="text-sm font-medium">
            {saveState === 'saved' && <span className="text-green-800">✓ {t('save.saved')}</span>}
            {saveState === 'unsaved' && <span>● {t('save.unsaved')}</span>}
            {saveState === 'saving' && <span>{t('save.saving')}</span>}
          </p>
          <button
            type="button"
            onClick={onSave}
            disabled={!dirty || saving}
            className="rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {saving ? t('save.saving') : t('save.save')}
          </button>
        </div>
      </div>

      {project.mission_id && (
        <p className="rounded-md bg-indigo-50 p-3 text-sm">
          {t('guidedIntro')}{' '}
          <Link href={`/missions/${project.mission_id}`} className="font-medium text-brand underline">
            →
          </Link>
        </p>
      )}
      <FormAlert message={message} />
      <p className="text-sm text-slate-700">{t('canvas.hint')}</p>

      <div className="grid gap-4 lg:grid-cols-[200px_1fr_280px]">
        <Palette catalog={catalog} onAdd={onAdd} />
        <Canvas
          graph={graph}
          catalog={catalog}
          names={names}
          selectedId={selectedId}
          onSelect={setSelectedId}
          onMove={(id, x, y) => setGraph((g) => moveNode(g, id, x, y))}
          onConnect={onConnect}
          onDeleteNodes={onDeleteNodes}
          onDeleteEdges={(ids) => setGraph((g) => removeEdges(g, ids))}
        />
        <PropertiesPanel
          graph={graph}
          catalog={catalog}
          node={selected}
          onConfig={(id, name, value: ConfigValue) => setGraph((g) => setConfig(g, id, name, value))}
          onConnect={onConnect}
          onDelete={(id) => onDeleteNodes([id])}
          onDisconnect={(id) => setGraph((g) => removeEdges(g, [id]))}
        />
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <FeedbackPanel
          issues={issues}
          checks={checks}
          checking={checking}
          unavailable={unavailable}
          showChecklist={project.mission_id !== null}
        />
        <ArchitectureText graph={graph} />
      </div>
    </div>
  );
}
