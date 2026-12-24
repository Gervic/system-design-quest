import { getTranslations, setRequestLocale } from 'next-intl/server';
import { LogoutButton } from '@/components/LogoutButton';
import { redirect } from '@/i18n/routing';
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
  const t = await getTranslations('dashboard');
  const name = me.profile?.display_name || me.profile?.username || me.email || '';
  const level = me.profile?.current_career_level ?? 'tech_explorer';

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">{t('title', { name })}</h1>
      <dl className="grid grid-cols-2 gap-4 rounded-md border border-slate-200 bg-white p-4">
        <div>
          <dt className="text-sm text-slate-600">{t('careerLevel')}</dt>
          <dd className="font-semibold">{t.has(`careerLevels.${level}`) ? t(`careerLevels.${level}`) : level}</dd>
        </div>
        <div>
          <dt className="text-sm text-slate-600">{t('xp')}</dt>
          <dd className="font-semibold">{me.profile?.total_xp ?? 0}</dd>
        </div>
      </dl>
      <LogoutButton />
    </div>
  );
}
