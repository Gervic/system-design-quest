import { useTranslations } from 'next-intl';
import { compareRuns, percent, type Delta } from '@/lib/simulation/compare';
import { componentLabels } from '@/lib/simulation/labels';
import type { Run } from '@/lib/simulation/types';

const fmt = (n: number) => new Intl.NumberFormat('en', { maximumFractionDigits: 1 }).format(n);

export function CompareRuns({ before, after, onClose }: { before: Run; after: Run; onClose: () => void }) {
  const t = useTranslations('simulation');
  const tb = useTranslations('builder');
  const c = compareRuns(before, after);
  const labels = componentLabels([...before.result.components, ...after.result.components], (type) =>
    tb.has(`components.${type}.name`) ? tb(`components.${type}.name`) : type,
  );
  const names = (ids: string[]) => ids.map((id) => labels.get(id) ?? id).join(', ');

  // `higherIsBetter` decides whether a change is an improvement; the verdict is always written out, not only coloured.
  const row = (name: string, d: Delta, show: (n: number) => string, higherIsBetter: boolean) => {
    const verdict = d.change === 0 ? 'same' : (d.change > 0) === higherIsBetter ? 'better' : 'worse';
    const sign = d.change > 0 ? '+' : '';
    return (
      <tr key={name} className="border-b border-slate-200">
        <th scope="row" className="p-2 font-medium">{name}</th>
        <td className="p-2">{show(d.before)}</td>
        <td className="p-2">{show(d.after)}</td>
        <td className="p-2">
          {sign}
          {show(d.change)} <span className="font-semibold">({t(`compare.${verdict}`)})</span>
        </td>
      </tr>
    );
  };

  return (
    <section aria-labelledby="sim-compare" className="space-y-3 rounded-md border-2 border-brand p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 id="sim-compare" className="text-xl font-semibold">{t('compare.title')}</h2>
          <p className="text-sm text-slate-700">{t('compare.intro')}</p>
        </div>
        <button type="button" onClick={onClose} className="rounded-md border border-slate-400 px-3 py-1 text-sm font-medium focus:outline-none focus-visible:ring-2 focus-visible:ring-brand">
          {t('compare.close')}
        </button>
      </div>
      {!c.sameScenario && <p role="note" className="rounded-md bg-amber-50 p-2 text-sm">⚠ {t('compare.differentScenario')}</p>}
      {c.sameScenario && !c.sameLoad && <p role="note" className="rounded-md bg-amber-50 p-2 text-sm">⚠ {t('compare.differentLoad')}</p>}
      <div className="overflow-x-auto">
        <table className="w-full min-w-[28rem] border-collapse text-left text-sm">
          <caption className="sr-only">{t('compare.caption')}</caption>
          <thead>
            <tr className="border-b-2 border-slate-400">
              <th scope="col" className="p-2">{t('compare.colMetric')}</th>
              <th scope="col" className="p-2">{t('compare.colBefore')}</th>
              <th scope="col" className="p-2">{t('compare.colAfter')}</th>
              <th scope="col" className="p-2">{t('compare.colChange')}</th>
            </tr>
          </thead>
          <tbody>
            {row(t('compare.successRate'), c.successRate, percent, true)}
            {row(t('compare.successful'), c.successfulRps, fmt, true)}
            {row(t('compare.failed'), c.failedRps, fmt, false)}
            {row(t('compare.dbQueries'), c.databaseQps, fmt, false)}
          </tbody>
        </table>
      </div>
      <ul className="space-y-1 text-sm">
        {c.resolved.length > 0 && <li>✓ {t('compare.resolved', { names: names(c.resolved) })}</li>}
        {c.introduced.length > 0 && <li>✕ {t('compare.introduced', { names: names(c.introduced) })}</li>}
        {c.resolved.length === 0 && c.introduced.length === 0 && <li>{t('compare.noChange')}</li>}
      </ul>
    </section>
  );
}
