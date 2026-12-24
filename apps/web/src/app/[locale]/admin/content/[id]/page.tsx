import { setRequestLocale } from 'next-intl/server';
import { DraftReview } from '@/components/admin/DraftReview';
import { getDraft } from '@/lib/api/admin-content';
import { getTracks } from '@/lib/api/learning';
import { requireAdmin } from '@/lib/auth/admin';

export const dynamic = 'force-dynamic';

export default async function AdminDraftPage({ params: { locale, id } }: { params: { locale: string; id: string } }) {
  setRequestLocale(locale);
  await requireAdmin(locale);
  const [draft, tracks] = await Promise.all([getDraft(id, locale), getTracks(locale)]);
  const modules = tracks.flatMap((t) => t.modules.map((m) => ({ slug: m.slug, name: m.name })));
  return (
    <div className="relative left-1/2 w-[min(96vw,56rem)] -translate-x-1/2">
      <DraftReview initial={draft} modules={modules} />
    </div>
  );
}
