import { getTranslations, setRequestLocale } from 'next-intl/server';
import { GenerateForm } from '@/components/admin/GenerateForm';
import { Link } from '@/i18n/routing';
import { listDrafts } from '@/lib/api/admin-content';
import { requireAdmin } from '@/lib/auth/admin';

export const dynamic = 'force-dynamic';
const STATUSES = ['ready_for_review', 'invalid', 'failed', 'approved', 'rejected', 'published'] as const;
const ICON: Record<string, string> = { ready_for_review: '●', invalid: '✕', failed: '⚠', approved: '✓', rejected: '–', published: '★' };

export default async function AdminContentPage({ params: { locale }, searchParams }: { params: { locale: string }; searchParams: { status?: string } }) {
  setRequestLocale(locale);
  await requireAdmin(locale);
  const filter = STATUSES.find((s) => s === searchParams.status);
  const [t, drafts] = await Promise.all([getTranslations('admin'), listDrafts(locale, filter)]);
  return (
    <div className="space-y-8">
      <header className="space-y-1">
        <h1 className="text-3xl font-bold">{t('title')}</h1>
        <p className="text-slate-700">{t('subtitle')}</p>
        <p className="rounded-md bg-indigo-50 p-3 text-sm">{t('intro')}</p>
      </header>

      <GenerateForm />

      <section aria-labelledby="drafts-title" className="space-y-3">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <h2 id="drafts-title" className="text-xl font-semibold">{t('list.title')}</h2>
          <form method="get" className="flex items-end gap-2">
            <div>
              <label htmlFor="status-filter" className="block text-sm">{t('list.filterLabel')}</label>
              <select id="status-filter" name="status" defaultValue={filter ?? ''} className="rounded-md border border-slate-400 p-2">
                <option value="">{t('list.filterAll')}</option>
                {STATUSES.map((s) => <option key={s} value={s}>{t(`status.${s}`)}</option>)}
              </select>
            </div>
            <button type="submit" className="rounded-md border border-slate-400 px-3 py-2 text-sm font-medium hover:bg-slate-50">OK</button>
          </form>
        </div>
        {drafts.length === 0 ? (
          <p>{t('list.empty')}</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[36rem] border-collapse text-left text-sm">
              <caption className="sr-only">{t('list.caption')}</caption>
              <thead>
                <tr className="border-b-2 border-slate-400">
                  <th scope="col" className="p-2">{t('list.colTitle')}</th>
                  <th scope="col" className="p-2">{t('list.colStatus')}</th>
                  <th scope="col" className="p-2">{t('list.colLevel')}</th>
                  <th scope="col" className="p-2">{t('list.colLanguage')}</th>
                  <th scope="col" className="p-2">{t('list.colCreated')}</th>
                </tr>
              </thead>
              <tbody>
                {drafts.map((d) => (
                  <tr key={d.id} className="border-b border-slate-200">
                    <th scope="row" className="p-2 font-medium">
                      <Link href={`/admin/content/${d.id}`} className="text-brand underline">{d.title ?? d.topic}</Link>
                      <span className="block text-xs font-normal text-slate-600">{d.topic}</span>
                    </th>
                    <td className="p-2"><span aria-hidden="true">{ICON[d.status]} </span>{t(`status.${d.status}`)}</td>
                    <td className="p-2">{t(`levels.${d.level}`)}</td>
                    <td className="p-2">{t(`languages.${d.language}`)}</td>
                    <td className="p-2">{new Date(d.created_at).toLocaleString(locale)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
