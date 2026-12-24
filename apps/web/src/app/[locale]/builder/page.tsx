import { getFormatter, getTranslations, setRequestLocale } from 'next-intl/server';
import { CreateProjectButton } from '@/components/builder/CreateProjectButton';
import { Link } from '@/i18n/routing';
import { listProjects } from '@/lib/api/architecture';

export const dynamic = 'force-dynamic';

export default async function BuilderPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const [projects, t, format] = await Promise.all([listProjects(locale), getTranslations('builder'), getFormatter()]);
  return (
    <div className="space-y-6">
      <header className="space-y-1">
        <h1 className="text-2xl font-bold">{t('title')}</h1>
        <p className="text-slate-700">{t('subtitle')}</p>
      </header>
      <CreateProjectButton label={t('newProject')} />
      <section aria-labelledby="projects" className="space-y-3">
        <h2 id="projects" className="text-xl font-semibold">
          {t('projects')}
        </h2>
        {projects.length === 0 ? (
          <p>{t('noProjects')}</p>
        ) : (
          <ul className="space-y-2">
            {projects.map((p) => (
              <li key={p.id}>
                <Link
                  href={`/builder/${p.id}`}
                  className="flex items-center justify-between rounded-md border border-slate-300 bg-white px-4 py-3 hover:border-brand focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
                >
                  <span className="font-medium">{p.title}</span>
                  <span className="text-sm text-slate-600">
                    {t('version', { n: p.version_number })} · {format.dateTime(new Date(`${p.updated_at}Z`), { dateStyle: 'medium' })}
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
