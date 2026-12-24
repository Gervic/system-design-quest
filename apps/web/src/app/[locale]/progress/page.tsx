import { getFormatter, getTranslations, setRequestLocale } from 'next-intl/server';
import { XpBar } from '@/components/XpBar';
import { getAchievements, getXpHistory } from '@/lib/api/gamification';
import { getProgress } from '@/lib/api/learning';

export const dynamic = 'force-dynamic';

export default async function ProgressPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const [progress, achievements, history, t, tc, format] = await Promise.all([
    getProgress(locale),
    getAchievements(locale),
    getXpHistory(locale),
    getTranslations('progress'),
    getTranslations('careers'),
    getFormatter(),
  ]);
  const career = (code: string) => (tc.has(code) ? tc(code) : code);
  const achievementText = (code: string | null, field: 'name' | 'description', fallback: string | null) =>
    code && t.has(`achievementItems.${code}.${field}`) ? t(`achievementItems.${code}.${field}`) : (fallback ?? '');

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-bold">{t('title')}</h1>

      <section aria-labelledby="career" className="space-y-3 rounded-md border border-slate-200 bg-white p-4">
        <h2 id="career" className="text-sm text-slate-600">
          {t('career')}
        </h2>
        <p className="text-xl font-semibold">{career(progress.current_career_level)}</p>
        <p className="text-sm">
          {t('level', { level: progress.level })} · {t('xpTotal', { xp: progress.total_xp })}
        </p>
        <XpBar value={progress.xp_into_level} max={progress.xp_per_level} label={t('xpBar')} />
        <p className="text-sm text-slate-700">
          {progress.next_career_level && progress.xp_to_next_career_level !== null
            ? t('toNext', { xp: progress.xp_to_next_career_level, career: career(progress.next_career_level) })
            : t('topCareer')}
        </p>
      </section>

      <section aria-labelledby="achievements" className="space-y-3">
        <h2 id="achievements" className="text-xl font-semibold">
          {t('achievements')}
        </h2>
        <ul className="grid gap-3 sm:grid-cols-2">
          {achievements.map((a) => (
            <li
              key={a.id}
              className={`rounded-md border p-3 ${a.unlocked ? 'border-green-700 bg-green-50' : 'border-slate-300 bg-white'}`}
            >
              <p className="font-semibold">
                <span aria-hidden="true">{a.unlocked ? '🏆 ' : '🔒 '}</span>
                {achievementText(a.code, 'name', a.name)}
              </p>
              <p className="text-sm text-slate-700">{achievementText(a.code, 'description', a.description)}</p>
              <p className="mt-1 text-sm font-medium">{a.unlocked ? t('unlocked') : t('locked')}</p>
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="history" className="space-y-3">
        <h2 id="history" className="text-xl font-semibold">
          {t('history')}
        </h2>
        {history.length === 0 ? (
          <p>{t('noHistory')}</p>
        ) : (
          <ul className="divide-y divide-slate-200 rounded-md border border-slate-200 bg-white">
            {history.map((e) => (
              <li key={e.id} className="flex items-center justify-between px-4 py-2">
                <span>
                  {t.has(`events.${e.event_type}`) ? t(`events.${e.event_type}`) : e.event_type}
                  <span className="ml-2 text-sm text-slate-600">
                    {format.dateTime(new Date(`${e.created_at}Z`), { dateStyle: 'medium' })}
                  </span>
                </span>
                <span className="font-semibold text-green-800">+{e.xp_amount} XP</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
