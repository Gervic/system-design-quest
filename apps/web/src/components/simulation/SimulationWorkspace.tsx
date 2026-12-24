'use client';

import { useLocale, useTranslations } from 'next-intl';
import { useState } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { useRouter } from '@/i18n/routing';
import { fetchRun, runSimulation, type SimulationError } from '@/lib/simulation/client';
import type { Run, RunSummary, Scenario } from '@/lib/simulation/types';
import { CompareRuns } from './CompareRuns';
import { SimulationResult } from './SimulationResult';

const MAX_RPS = 100_000;

export function parseLoad(raw: string): { ok: true; value: number | undefined } | { ok: false } {
  const text = raw.trim();
  if (text === '') return { ok: true, value: undefined };
  if (!/^\d{1,6}$/.test(text)) return { ok: false };
  const n = Number(text);
  return n >= 1 && n <= MAX_RPS ? { ok: true, value: n } : { ok: false };
}

export function SimulationWorkspace({
  architectureId,
  scenarios,
  history,
  initialScenario,
}: {
  architectureId: string;
  scenarios: Scenario[];
  history: RunSummary[];
  /** Optional scenario to preselect (e.g. the one a mission asks for). Ignored when unknown. */
  initialScenario?: string;
}) {
  const t = useTranslations('simulation');
  const locale = useLocale();
  const router = useRouter();
  const [slug, setSlug] = useState(
    scenarios.find((s) => s.slug === initialScenario)?.slug ?? scenarios[0]?.slug ?? '',
  );
  const [load, setLoad] = useState('');
  const [loadError, setLoadError] = useState(false);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<SimulationError | null>(null);
  const [current, setCurrent] = useState<Run | null>(null);
  const [selected, setSelected] = useState<string[]>([]);
  const [compare, setCompare] = useState<{ before: Run; after: Run } | null>(null);
  const [compareMessage, setCompareMessage] = useState('');

  const scenario = scenarios.find((s) => s.slug === slug);
  const name = (s: string) => (t.has(`scenarios.${s}.name`) ? t(`scenarios.${s}.name`) : s);
  const when = (iso: string) => new Date(iso).toLocaleString(locale);

  function fail(code: SimulationError) {
    if (code === 'unauthorized') router.push('/login');
    setError(code);
  }

  async function onRun(e: React.FormEvent) {
    e.preventDefault();
    if (running) return;
    const parsed = parseLoad(load);
    setLoadError(!parsed.ok);
    if (!parsed.ok) return;
    setRunning(true);
    setError(null);
    const result = await runSimulation({
      architecture_id: architectureId,
      scenario_slug: slug,
      ...(parsed.value === undefined ? {} : { requests_per_second: parsed.value }),
    });
    setRunning(false);
    if (!result.ok) return fail(result.code);
    setCurrent(result.run);
    setCompare(null);
    router.refresh(); // reloads the history list on the server
  }

  async function open(id: string) {
    setError(null);
    const result = await fetchRun(id);
    if (!result.ok) return fail(result.code === 'unavailable' ? 'unavailable' : result.code);
    setCurrent(result.run);
    setCompare(null);
  }

  function toggle(id: string) {
    setCompareMessage('');
    setSelected((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : prev.length >= 2 ? [prev[1], id] : [...prev, id]));
  }

  async function onCompare() {
    if (selected.length !== 2) {
      setCompareMessage(t('history.compareNeedTwo'));
      return;
    }
    const [a, b] = await Promise.all(selected.map((id) => fetchRun(id)));
    if (!a.ok || !b.ok) {
      setError('unavailable');
      return;
    }
    // "before" is the older run.
    const [before, after] = a.run.created_at <= b.run.created_at ? [a.run, b.run] : [b.run, a.run];
    setCompare({ before, after });
  }

  return (
    <div className="space-y-8">
      <form onSubmit={onRun} noValidate className="space-y-4 rounded-md border border-slate-300 p-4">
        <fieldset className="space-y-2" disabled={running}>
          <legend className="font-semibold">{t('scenarioLabel')}</legend>
          {scenarios.map((s) => (
            <label key={s.slug} className="flex cursor-pointer items-start gap-2 rounded-md p-2 hover:bg-slate-50">
              <input type="radio" name="scenario" value={s.slug} checked={slug === s.slug} onChange={() => setSlug(s.slug)} className="mt-1" />
              <span>
                <span className="block font-medium">{name(s.slug)}</span>
                <span className="block text-sm text-slate-700">{t.has(`scenarios.${s.slug}.description`) ? t(`scenarios.${s.slug}.description`) : s.description}</span>
              </span>
            </label>
          ))}
        </fieldset>
        <div>
          <label htmlFor="sim-load" className="block font-medium">{t('loadLabel')}</label>
          <input
            id="sim-load"
            inputMode="numeric"
            value={load}
            onChange={(e) => setLoad(e.target.value)}
            disabled={running}
            aria-invalid={loadError}
            aria-describedby={loadError ? 'sim-load-hint sim-load-error' : 'sim-load-hint'}
            className="mt-1 w-40 rounded-md border border-slate-400 p-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
          />
          <p id="sim-load-hint" className="text-sm text-slate-700">{t('loadHint', { rps: scenario?.requests_per_second ?? '' })}</p>
          {loadError && <p id="sim-load-error" className="text-sm font-medium text-red-800">⚠ {t('loadInvalid')}</p>}
        </div>
        <button
          type="submit"
          disabled={running || !slug}
          className="rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {running ? t('running') : t('run')}
        </button>
        <p role="status" className="sr-only">{running ? t('runningStatus') : ''}</p>
      </form>

      <FormAlert message={error ? t(`errors.${error}`) : undefined} />

      {compare && <CompareRuns before={compare.before} after={compare.after} onClose={() => setCompare(null)} />}
      {current && <SimulationResult run={current} />}

      <section aria-labelledby="sim-history" className="space-y-3">
        <h2 id="sim-history" className="text-xl font-semibold">{t('history.title')}</h2>
        {history.length === 0 ? (
          <p>{t('history.empty')}</p>
        ) : (
          <>
            <p className="text-sm text-slate-700">{t('history.compareHint')}</p>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[34rem] border-collapse text-left text-sm">
                <caption className="sr-only">{t('history.caption')}</caption>
                <thead>
                  <tr className="border-b-2 border-slate-400">
                    <th scope="col" className="p-2">{t('history.colCompare')}</th>
                    <th scope="col" className="p-2">{t('history.colWhen')}</th>
                    <th scope="col" className="p-2">{t('history.colScenario')}</th>
                    <th scope="col" className="p-2">{t('history.colVersion')}</th>
                    <th scope="col" className="p-2">{t('history.colResult')}</th>
                    <th scope="col" className="p-2">{t('history.colView')}</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((r) => (
                    <tr key={r.id} className="border-b border-slate-200">
                      <td className="p-2">
                        <input
                          type="checkbox"
                          checked={selected.includes(r.id)}
                          onChange={() => toggle(r.id)}
                          aria-label={t('history.compareSelect', { when: when(r.created_at) })}
                        />
                      </td>
                      <th scope="row" className="p-2 font-normal">{when(r.created_at)}</th>
                      <td className="p-2">
                        {name(r.scenario.slug)} · {r.scenario.requests_per_second}/s
                      </td>
                      <td className="p-2">{t('history.version', { n: r.architecture_version_number })}</td>
                      <td className="p-2">
                        {t(`outcome.${r.outcome}`)} · {Math.round(r.success_rate * 1000) / 10}%
                      </td>
                      <td className="p-2">
                        <button type="button" onClick={() => open(r.id)} className="font-medium text-brand underline focus:outline-none focus-visible:ring-2 focus-visible:ring-brand">
                          {t('history.view')}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <button
              type="button"
              onClick={onCompare}
              className="rounded-md border border-brand px-4 py-2 font-semibold text-brand hover:bg-indigo-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
            >
              {t('history.compareButton')}
            </button>
            <p role="status" className="text-sm font-medium">{compareMessage}</p>
          </>
        )}
      </section>
    </div>
  );
}
