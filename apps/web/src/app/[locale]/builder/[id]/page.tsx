import { setRequestLocale } from 'next-intl/server';
import { MentorPanel } from '@/components/mentor/MentorPanel';
import { BuilderEditor } from '@/components/builder/BuilderEditor';
import { getComponents, getProject } from '@/lib/api/architecture';

export const dynamic = 'force-dynamic';

export default async function BuilderEditorPage({ params: { locale, id } }: { params: { locale: string; id: string } }) {
  setRequestLocale(locale);
  const [project, catalog] = await Promise.all([getProject(id, locale), getComponents(locale)]);
  // The editor needs room: break out of the narrow reading column used by other pages.
  return (
    <div className="relative left-1/2 w-[min(96vw,1200px)] -translate-x-1/2">
      <BuilderEditor project={project} catalog={catalog} />
      <div className="mt-6">
        <MentorPanel architectureId={project.id} missionId={project.mission_id} />
      </div>
    </div>
  );
}
