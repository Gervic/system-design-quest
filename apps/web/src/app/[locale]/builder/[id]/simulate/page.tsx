import { getTranslations, setRequestLocale } from 'next-intl/server';
import { MentorPanel } from '@/components/mentor/MentorPanel';
import { SimulationWorkspace } from '@/components/simulation/SimulationWorkspace';
import { Link } from '@/i18n/routing';
import { getProject } from '@/lib/api/architecture';
import { getScenarios, listRuns } from '@/lib/api/simulation';

export const dynamic = 'force-dynamic';

export default async function SimulatePage({
  params: { locale, id },
  searchParams,
}: {
  params: { locale: string; id: string };
  searchParams: { scenario?: string };
}) {
  setRequestLocale(locale);
  const [project, scenarios, history, t] = await Promise.all([
    getProject(id, locale),
    getScenarios(locale),
    listRuns(id, locale),
    getTranslations('simulation'),
  ]);
  return (
    <div className="space-y-6">
      <div>
        <Link href={`/builder/${id}`} className="text-sm font-medium text-brand underline">
          <span aria-hidden="true">← </span>
          {t('back')}
        </Link>
        <h1 className="text-3xl font-bold">{t('title')}</h1>
        <p className="text-slate-700">{t('subtitle')}</p>
        <p className="mt-2 rounded-md bg-indigo-50 p-3 text-sm">{t('forVersion', { n: project.version_number, title: project.title })}</p>
        <p className="mt-2 text-sm text-slate-700">{t('unsavedNote')}</p>
      </div>
      <SimulationWorkspace architectureId={id} scenarios={scenarios} history={history} initialScenario={searchParams.scenario} />
      <MentorPanel architectureId={project.id} missionId={project.mission_id} />
    </div>
  );
}
