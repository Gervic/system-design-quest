import { getTranslations, setRequestLocale } from 'next-intl/server';
import { Link } from '@/i18n/routing';
import { getTracks } from '@/lib/api/learning';

export const dynamic = 'force-dynamic';

const STATUS_ICON = { not_started: '○', in_progress: '◐', completed: '✓' } as const;

export default async function LearnPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const [tracks, t] = await Promise.all([getTracks(locale), getTranslations('learn')]);
  // Names come from the catalog by slug (with the API value as fallback) so they follow the UI language.
  const label = (ns: 'tracks' | 'modules', slug: string, fallback: string) =>
    t.has(`${ns}.${slug}`) ? t(`${ns}.${slug}`) : fallback;

  return (
    <div className="space-y-8">
      <header className="space-y-1">
        <h1 className="text-2xl font-bold">{t('title')}</h1>
        <p className="text-slate-700">{t('subtitle')}</p>
      </header>
      {tracks.map((track) => (
        <section key={track.id} aria-labelledby={`track-${track.id}`} className="space-y-4">
          <h2 id={`track-${track.id}`} className="text-xl font-semibold">
            {label('tracks', track.slug, track.name)}
          </h2>
          {track.modules
            .filter((m) => m.lessons.length > 0)
            .map((module) => (
              <div key={module.id} className="space-y-2">
                <h3 className="font-medium text-slate-800">{label('modules', module.slug, module.name)}</h3>
                <ul className="space-y-2">
                  {module.lessons.map((lesson) => (
                    <li key={lesson.id}>
                      <Link
                        href={`/learn/lessons/${lesson.id}`}
                        className="flex items-center justify-between rounded-md border border-slate-300 bg-white px-4 py-3 hover:border-brand focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
                      >
                        <span className="font-medium">{lesson.title}</span>
                        <span className="text-sm text-slate-700">
                          <span aria-hidden="true">{STATUS_ICON[lesson.status]} </span>
                          {t(`status.${lesson.status}`)}
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
        </section>
      ))}
    </div>
  );
}
