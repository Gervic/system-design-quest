import { getTranslations, setRequestLocale } from 'next-intl/server';
import { CompleteMissionButton } from '@/components/CompleteMissionButton';
import { CreateProjectButton } from '@/components/builder/CreateProjectButton';
import { Link } from '@/i18n/routing';
import { listProjects } from '@/lib/api/architecture';
import { getMission, getMissions } from '@/lib/api/gamification';

export const dynamic = 'force-dynamic';

// Display hint only: preselects the scenario a mission asks for. The server decides what counts.
const MISSION_SCENARIO: Record<string, string> = {
  'build-first-app': 'steady-traffic',
  'handle-traffic': 'growing-traffic',
  'make-it-faster': 'popular-pages',
  'never-go-down': 'peak-server-failure',
};

export default async function MissionPage({ params: { locale, id } }: { params: { locale: string; id: string } }) {
  setRequestLocale(locale);
  const [mission, all, t, tb, projects] = await Promise.all([
    getMission(id, locale),
    getMissions(locale),
    getTranslations('missions'),
    getTranslations('builder'),
    listProjects(locale),
  ]);
  const slug = mission.slug;
  const title = t.has(`items.${slug}.title`) ? t(`items.${slug}.title`) : mission.title;
  const story = t.has(`items.${slug}.story`) ? t(`items.${slug}.story`) : null;
  const slugToTitle = new Map(all.map((m) => [m.slug, m.title]));

  // Requirement values are slugs/numbers; show them with localized, human-readable names.
  const describe = (type: string, value: string) => {
    if (type === 'complete_lesson') return t('requirement.complete_lesson', { value: t.has(`lessons.${value}`) ? t(`lessons.${value}`) : value });
    if (type === 'prerequisite_mission') {
      const name = t.has(`items.${value}.title`) ? t(`items.${value}.title`) : (slugToTitle.get(value) ?? value);
      return t('requirement.prerequisite_mission', { value: name });
    }
    if (type === 'build_architecture') {
      return t.has(`requirement.build_architecture_${value}`) ? t(`requirement.build_architecture_${value}`) : t('requirement.build_architecture');
    }
    if (type === 'simulation_passed') {
      return t.has(`requirement.simulation_passed_${value}`) ? t(`requirement.simulation_passed_${value}`) : t('requirement.simulation_passed');
    }
    if (type === 'min_xp') return t('requirement.min_xp', { value });
    return t('requirement.unknown');
  };

  const needsBuild = mission.requirements.some((r) => r.type === 'build_architecture');
  const existingProject = projects.find((p) => p.mission_id === mission.id);
  const needsSimulation = mission.requirements.some((r) => r.type === 'simulation_passed');
  const simulationMet = mission.requirements.some((r) => r.type === 'simulation_passed' && r.met);
  const allMet = mission.requirements.every((r) => r.met);
  const canComplete = mission.status === 'available' && allMet;

  return (
    <article className="space-y-6">
      <Link href="/missions" className="text-sm font-medium text-brand underline">
        <span aria-hidden="true">← </span>
        {t('back')}
      </Link>
      <header className="space-y-2">
        <h1 className="text-3xl font-bold">{title}</h1>
        <p className="text-sm font-medium text-slate-700">
          {t(`status.${mission.status}`)} · {t('reward', { xp: mission.xp_reward })}
        </p>
        {story && <p className="rounded-md bg-indigo-50 p-4">{story}</p>}
      </header>
      <section aria-labelledby="reqs" className="space-y-3">
        <h2 id="reqs" className="text-xl font-semibold">
          {t('requirementsTitle')}
        </h2>
        <ul className="space-y-2">
          {mission.requirements.map((r) => (
            <li key={`${r.type}:${r.value}`} className="flex items-start gap-2">
              <span aria-hidden="true">{r.met ? '✓' : '○'}</span>
              <span>
                {describe(r.type, r.value)} <span className="text-sm text-slate-600">— {r.met ? t('met') : t('notMet')}</span>
              </span>
            </li>
          ))}
        </ul>
        {needsBuild && mission.status !== 'coming_soon' && (
          <div className="pt-1">
            {existingProject ? (
              <Link
                href={`/builder/${existingProject.id}`}
                className="inline-block rounded-md border border-brand px-4 py-2 font-semibold text-brand hover:bg-indigo-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
              >
                {tb('continueBuilding')}
              </Link>
            ) : (
              <CreateProjectButton label={tb('buildForMission')} missionId={mission.id} missionSlug={mission.slug} primary={false} />
            )}
          </div>
        )}
        {needsSimulation && existingProject && !simulationMet && mission.status !== 'coming_soon' && (
          <div className="pt-1">
            <Link
              href={`/builder/${existingProject.id}/simulate${MISSION_SCENARIO[slug] ? `?scenario=${MISSION_SCENARIO[slug]}` : ''}`}
              className="inline-block rounded-md border border-brand px-4 py-2 font-semibold text-brand hover:bg-indigo-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
            >
              {tb('simulate')}
            </Link>
          </div>
        )}
        {mission.requirements.some((r) => r.type === 'complete_lesson' && !r.met) && (
          <Link href="/learn" className="inline-block font-medium text-brand underline">
            {t('goToLessons')}
          </Link>
        )}
      </section>
      {mission.status === 'coming_soon' ? (
        <p>{t('comingSoonHint')}</p>
      ) : (
        <CompleteMissionButton missionId={mission.id} completed={mission.status === 'completed'} canComplete={canComplete} />
      )}
    </article>
  );
}
