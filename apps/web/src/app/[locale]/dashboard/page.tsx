import { getTranslations, setRequestLocale } from 'next-intl/server';
import { LogoutButton } from '@/components/LogoutButton';
import { VerifyEmailBanner } from '@/components/VerifyEmailBanner';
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
  const [t, progress] = await Promise.all([getTranslations('dashboard'), getProgress(locale)])
  const tc = await getTranslations('careers');
  const tn = await getTranslations('dashboardLinks');
  const ta = await getTranslations('admin');
  const name = me.profile?.display_name || me.profile?.username || me.email || '';
  const level = progress.current_career_level;

  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-2xl font-bold">{t('title', { name })}</h1>
      {!me.email_verified && <VerifyEmailBanner />}
      <dl className="grid grid-cols-2 gap-4 rounded-md border border-slate-200 bg-white p-4">
        <div>
          <dt className="text-sm text-slate-600">{t('careerLevel')}</dt>
          <dd className="font-semibold">{tc.has(level) ? tc(level) : level}</dd>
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
      <nav aria-label={tn('label')} className="flex flex-wrap gap-3">
        {(['learn', 'missions', 'builder', 'progress'] as const).map((key, i) => (
          <Link
            key={key}
            href={`/${key}`}
            className={`rounded-md px-4 py-2 font-semibold focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 ${i === 0 ? 'bg-brand text-white hover:bg-brand-dark' : 'border border-slate-400 hover:bg-slate-100'}`}
          >
            {tn(key)}
          </Link>
        ))}
      </nav>
      {me.is_admin && (
        <p>
          <Link href="/admin/content" className="font-medium text-brand underline">
            {ta('nav')}
          </Link>
        </p>
      )}
      <div>
        <LogoutButton />
      </div>
    </div>
  );
}
