import { getTranslations, setRequestLocale } from 'next-intl/server';
import { LogoutButton } from '@/components/LogoutButton';
import { Link, redirect } from '@/i18n/routing';
import { getProgress } from '@/lib/api/learning';
import { backendMe } from '@/lib/auth/server';
import { getSessionToken } from '@/lib/auth/session';

// Reads the session cookie, so it must never be cached or prerendered.
export const dynamic = 'force-dynamic';

export default async function DashboardPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const token = getSessionToken();
  const result = token ? await backendMe(token) : null;
  if (result === null || !result.ok) {
    return redirect({ href: '/login', locale });
  }
  const me = result.data;
  const [t, progress] = await Promise.all([getTranslations('dashboard'), getProgress(locale)]);
  const name = me.profile?.display_name || me.profile?.username || me.email || '';
  const level = me.profile?.current_career_level ?? 'tech_explorer';

  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-2xl font-bold">{t('title', { name })}</h1>
      <dl className="grid grid-cols-2 gap-4 rounded-md border border-slate-200 bg-white p-4">
        <div>
          <dt className="text-sm text-slate-600">{t('careerLevel')}</dt>
          <dd className="font-semibold">{t.has(`careerLevels.${level}`) ? t(`careerLevels.${level}`) : level}</dd>
        </div>
        <div>
          <dt className="text-sm text-slate-600">{t('xp')}</dt>
          <dd className="font-semibold">{progress.total_xp}</dd>
        </div>
        <div>
          <dt className="text-sm text-slate-600">{t('lessonsProgress')}</dt>
          <dd className="font-semibold">
            {t('lessonsOf', { done: progress.lessons_completed, total: progress.lessons_total })}
          </dd>
        </div>
      </dl>
      <Link
        href="/learn"
        className="inline-block rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2"
      >
        {t('continue')}
      </Link>
      <div>
        <LogoutButton />
      </div>
    </div>
  );
}
