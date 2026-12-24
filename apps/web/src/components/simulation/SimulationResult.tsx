import { useTranslations } from 'next-intl';
import { componentLabels } from '@/lib/simulation/labels';
import { percent } from '@/lib/simulation/compare';
import type { ComponentStatus, Outcome, Run } from '@/lib/simulation/types';

const OUTCOME_ICON: Record<Outcome, string> = { healthy: '✓', degraded: '▲', failing: '✕' };
const OUTCOME_STYLE: Record<Outcome, string> = {
  healthy: 'border-green-700 bg-green-50 text-green-900',
  degraded: 'border-amber-700 bg-amber-50 text-amber-900',
  failing: 'border-red-700 bg-red-50 text-red-900',
};
const STATUS_ICON: Record<ComponentStatus, string> = { healthy: '✓', saturated: '▲', overloaded: '✕', failed: '✕', idle: '–', ignored: '○' };

const fmt = (n: number) => new Intl.NumberFormat('en', { maximumFractionDigits: 1 }).format(n);

export function SimulationResult({ run }: { run: Run }) {
  const t = useTranslations('simulation');
  const tb = useTranslations('builder');
  const { result } = run;
  const labels = componentLabels(result.components, (type) => (tb.has(`components.${type}.name`) ? tb(`components.${type}.name`) : type));
  const label = (id: unknown) => labels.get(String(id)) ?? String(id);
  const scenarioName = t.has(`scenarios.${run.scenario.slug}.name`) ? t(`scenarios.${run.scenario.slug}.name`) : run.scenario.slug;
  const m = result.metrics;

  const metric = (name: string, value: string) => (
    <div className="rounded-md border border-slate-300 p-3">
      <dt className="text-sm text-slate-700">{name}</dt>
      <dd className="text-xl font-semibold">{value}</dd>
    </div>
  );

  return (
    <section aria-labelledby="sim-result" className="space-y-5">
      <h2 id="sim-result" className="text-xl font-semibold">
        {t('result.title')}
      </h2>
      <div className={`rounded-md border-2 p-4 ${OUTCOME_STYLE[result.outcome]}`}>
        <p className="text-lg font-bold">
          <span aria-hidden="true">{OUTCOME_ICON[result.outcome]} </span>
          {t(`outcome.${result.outcome}`)}
        </p>
        <p>{t(`outcomeText.${result.outcome}`)}</p>
        <p className="mt-1 text-sm">
          {t('result.runInfo', { scenario: scenarioName, rps: run.scenario.requests_per_second, version: run.architecture_version_number })}
        </p>
      </div>

      <div>
        <h3 className="mb-2 font-semibold">{t('result.metricsTitle')}</h3>
        <dl className="grid gap-3 sm:grid-cols-3">
          {metric(t('result.successRate'), percent(m.success_rate))}
          {metric(t('result.offered'), fmt(m.offered_rps))}
          {metric(t('result.successful'), fmt(m.successful_rps))}
          {metric(t('result.failed'), fmt(m.failed_rps))}
          {metric(t('result.dbQueries'), fmt(m.database_queries_per_second))}
          {m.cache_hit_fraction !== null && metric(t('result.cacheHit'), percent(m.cache_hit_fraction))}
        </dl>
      </div>

      <div>
        <h3 className="mb-2 font-semibold">{t('result.componentsTitle')}</h3>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[34rem] border-collapse text-left text-sm">
            <caption className="sr-only">{t('result.componentsCaption')}</caption>
            <thead>
              <tr className="border-b-2 border-slate-400">
                <th scope="col" className="p-2">{t('result.colComponent')}</th>
                <th scope="col" className="p-2">{t('result.colStatus')}</th>
                <th scope="col" className="p-2">{t('result.colUsage')}</th>
                <th scope="col" className="p-2">{t('result.colOffered')}</th>
                <th scope="col" className="p-2">{t('result.colProcessed')}</th>
                <th scope="col" className="p-2">{t('result.colDropped')}</th>
              </tr>
            </thead>
            <tbody>
              {result.components.map((c) => (
                <tr key={c.id} className="border-b border-slate-200">
                  <th scope="row" className="p-2 font-medium">{label(c.id)}</th>
                  <td className="p-2">
                    <span aria-hidden="true">{STATUS_ICON[c.status]} </span>
                    {t(`status.${c.status}`)}
                  </td>
                  <td className="p-2">
                    {c.utilization === null ? t('result.unlimited') : percent(c.utilization)}
                    {c.capacity_rps !== null && <span className="block text-xs text-slate-600">{t('result.capacity', { n: fmt(c.capacity_rps) })}</span>}
                  </td>
                  <td className="p-2">{fmt(c.offered_rps)}</td>
                  <td className="p-2">{fmt(c.processed_rps)}</td>
                  <td className="p-2">{fmt(c.dropped_rps)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h3 className="mb-2 font-semibold">{t('result.bottlenecksTitle')}</h3>
        {result.bottlenecks.length === 0 ? (
          <p>{t('result.noBottlenecks')}</p>
        ) : (
          <ul className="space-y-2">
            {result.bottlenecks.map((b) => (
              <li key={`${b.component_id}:${b.kind}`} className="rounded-md border border-slate-300 p-3">
                {b.primary && <p className="text-sm font-semibold">★ {t('result.primary')}</p>}
                <p>
                  {t(`bottleneck.${b.kind}`, {
                    component: label(b.component_id),
                    offered: fmt(b.offered_rps),
                    capacity: b.capacity_rps === null ? '—' : fmt(b.capacity_rps),
                    lost: fmt(b.lost_rps),
                    usage: b.utilization === null ? '—' : percent(b.utilization),
                  })}
                </p>
                {b.loss_cause && b.kind !== 'no_traffic_source' && t.has(`cause.${b.loss_cause}`) && (
                  <p className="text-sm text-slate-700">{t(`cause.${b.loss_cause}`)}</p>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>

      <div>
        <h3 className="mb-2 font-semibold">{t('result.recommendationsTitle')}</h3>
        <ul className="list-disc space-y-1 pl-5">
          {result.recommendations.map((r) => (
            <li key={`${r.code}:${JSON.stringify(r.params ?? {})}`}>
              {t.has(`recommendation.${r.code}`)
                ? t(`recommendation.${r.code}`, { component: label(r.params?.component_id ?? '') })
                : r.code}
            </li>
          ))}
        </ul>
      </div>

      <details className="rounded-md border border-slate-300 p-3">
        <summary className="cursor-pointer font-semibold">{t('result.assumptionsTitle')}</summary>
        <p className="mt-2 text-sm text-slate-700">{t('result.assumptionsHint')}</p>
        <ul className="mt-2 list-disc space-y-1 pl-5 text-sm">
          {result.assumptions.map((a) => (
            <li key={a}>{t.has(`assumption.${a}`) ? t(`assumption.${a}`) : a}</li>
          ))}
        </ul>
      </details>

      <p className="text-xs text-slate-600">{t('result.technical', { engine: run.engine_version, hash: run.input_hash.slice(0, 8) })}</p>
    </section>
  );
}
