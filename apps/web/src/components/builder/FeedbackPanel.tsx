'use client';

import { useTranslations } from 'next-intl';
import type { Issue, MissionCheck } from '@/lib/builder/types';

type Props = { issues: Issue[]; checks: MissionCheck[]; checking: boolean; unavailable: boolean; showChecklist: boolean };

export function FeedbackPanel({ issues, checks, checking, unavailable, showChecklist }: Props) {
  const t = useTranslations('builder');
  const tc = useTranslations('builder.components');
  const tm = useTranslations('missions');

  const name = (type: unknown) => (typeof type === 'string' && tc.has(`${type}.name`) ? tc(`${type}.name`) : String(type ?? ''));
  const format = (i: Issue) => {
    if (!t.has(`issues.${i.code}`)) return t('issues.generic');
    const p = i.params;
    return t(`issues.${i.code}`, {
      type: name(p.type),
      source_type: name(p.source_type),
      target_type: name(p.target_type),
      field: String(p.field ?? ''),
    });
  };
  const errors = issues.filter((i) => i.severity === 'error');
  const warnings = issues.filter((i) => i.severity === 'warning');

  const list = (items: Issue[], icon: string) => (
    <ul className="space-y-1 text-sm">
      {items.map((i, idx) => (
        <li key={`${i.code}-${i.node_id ?? i.edge_id ?? idx}-${idx}`} className="flex gap-2">
          <span aria-hidden="true">{icon}</span>
          <span>{format(i)}</span>
        </li>
      ))}
    </ul>
  );

  return (
    <section aria-labelledby="feedback-title" className="space-y-4">
      <h2 id="feedback-title" className="font-semibold">
        {t('validation.title')}
      </h2>

      {showChecklist && checks.length > 0 && (
        <div>
          <h3 className="mb-1 text-sm font-medium">{t('rules.title')}</h3>
          <ul className="space-y-1 text-sm">
            {checks.map((c) => (
              <li key={c.rule} className="flex gap-2">
                <span aria-hidden="true">{c.met ? '✓' : '○'}</span>
                <span>
                  {t.has(`rules.${c.rule}`) ? t(`rules.${c.rule}`) : c.rule}
                  <span className="sr-only"> — {c.met ? tm('met') : tm('notMet')}</span>
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div aria-live="polite" className="space-y-3">
        {unavailable && <p className="text-sm">{t('validation.unavailable')}</p>}
        {checking && <p className="text-sm text-slate-600">{t('validation.checking')}</p>}
        {!checking && !unavailable && issues.length === 0 && <p className="text-sm">✓ {t('validation.allGood')}</p>}
        {errors.length > 0 && (
          <div>
            <h3 className="text-sm font-medium text-red-800">{t('validation.errors')}</h3>
            {list(errors, '⚠')}
          </div>
        )}
        {warnings.length > 0 && (
          <div>
            <h3 className="text-sm font-medium">{t('validation.warnings')}</h3>
            {list(warnings, '💡')}
          </div>
        )}
      </div>
    </section>
  );
}
