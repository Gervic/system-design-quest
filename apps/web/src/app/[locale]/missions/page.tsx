import { getTranslations, setRequestLocale } from 'next-intl/server';
import { Link } from '@/i18n/routing';
import { getMissions } from '@/lib/api/gamification';

export const dynamic = 'force-dynamic';

const ICON = { completed: '✓', available: '▶', locked: '🔒', coming_soon: '…' } as const;

export default async function MissionsPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const [missions, t] = await Promise.all([getMissions(locale), getTranslations('missions')]);
  const text = (slug: string, field: 'title' | 'description', fallback: string | null) =>
    t.has(`items.${slug}.${field}`) ? t(`items.${slug}.${field}`) : (fallback ?? '');

  return (
    <div className="space-y-6">
      <header className="space-y-1">
        <h1 className="text-2xl font-bold">{t('title')}</h1>
        <p className="text-slate-700">{t('subtitle')}</p>
      </header>
      <ol className="space-y-3">
        {missions.map((m) => {
          const body = (
            <>
              <div className="flex items-start justify-between gap-4">
                <h2 className="font-semibold">
                  {m.order}. {text(m.slug, 'title', m.title)}
                </h2>
                <span className="shrink-0 text-sm font-medium text-slate-800">
                  <span aria-hidden="true">{ICON[m.status]} </span>
                  {t(`status.${m.status}`)}
                </span>
              </div>
              <p className="text-sm text-slate-700">{text(m.slug, 'description', m.description)}</p>
              <p className="mt-1 text-sm text-slate-600">{t('reward', { xp: m.xp_reward })}</p>
            </>
          );
          return (
            <li key={m.id}>
              {m.status === 'coming_soon' ? (
                <div className="rounded-md border border-dashed border-slate-400 bg-slate-100 p-4">{body}</div>
              ) : (
                <Link
                  href={`/missions/${m.id}`}
                  className="block rounded-md border border-slate-300 bg-white p-4 hover:border-brand focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
                >
                  {body}
                </Link>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}
