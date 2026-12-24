'use client';

import { useTranslations } from 'next-intl';
import { useState } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { LessonContent } from '@/components/LessonContent';
import { Link, useRouter } from '@/i18n/routing';
import { approveDraft, publishDraft, rejectDraft, saveDraft, type AdminError } from '@/lib/admin/client';
import type { Draft, DraftStatus, GeneratedLesson, Issue } from '@/lib/admin/types';
import type { ContentBlock } from '@/lib/api/types';
import { LessonEditor } from './LessonEditor';

export const SLUG_RE = /^[a-z0-9][a-z0-9_-]{1,99}$/;
export const STATUS_ICON: Record<DraftStatus, string> = { ready_for_review: '●', invalid: '✕', failed: '⚠', approved: '✓', rejected: '–', published: '★' };
const EDITABLE: DraftStatus[] = ['ready_for_review', 'invalid', 'approved'];

export function StatusBadge({ status }: { status: DraftStatus }) {
  const t = useTranslations('admin');
  return <span className="rounded-full border border-slate-400 px-3 py-1 text-sm font-semibold"><span aria-hidden="true">{STATUS_ICON[status]} </span>{t(`status.${status}`)}</span>;
}

function IssueList({ issues }: { issues: Issue[] }) {
  const t = useTranslations('admin');
  const errors = issues.filter((i) => i.severity === 'error');
  const warnings = issues.filter((i) => i.severity === 'warning');
  const item = (i: Issue, icon: string) => (
    <li key={`${i.code}:${i.path}`}>
      <span aria-hidden="true">{icon} </span>
      {t.has(`issue.${i.code}`) ? t(`issue.${i.code}`) : i.code}
      {i.path && <span className="block text-xs text-slate-600">{t('review.at', { path: i.path })}</span>}
    </li>
  );
  return (
    <section aria-labelledby="rev-issues" className="space-y-2">
      <h2 id="rev-issues" className="text-lg font-semibold">{t('review.issuesTitle')}</h2>
      {issues.length === 0 && <p>✓ {t('review.noIssues')}</p>}
      {errors.length > 0 && (<><h3 className="font-medium text-red-800">{t('review.errorsTitle')}</h3><ul className="space-y-1">{errors.map((i) => item(i, '✕'))}</ul></>)}
      {warnings.length > 0 && (<><h3 className="font-medium text-amber-900">{t('review.warningsTitle')}</h3><ul className="space-y-1">{warnings.map((i) => item(i, '▲'))}</ul></>)}
    </section>
  );
}

function LessonPreview({ lesson, sources }: { lesson: GeneratedLesson; sources: Draft['approved_sources'] }) {
  const t = useTranslations('admin');
  const cited = lesson.references.map((r) => sources.find((s) => s.id === r)?.title ?? r);
  return (
    <section aria-labelledby="rev-preview" className="space-y-4">
      <h2 id="rev-preview" className="text-lg font-semibold">{t('review.previewTitle')}</h2>
      <article className="space-y-4 rounded-md border border-slate-300 p-4">
        <h3 className="text-2xl font-bold">{lesson.title}</h3>
        <ul className="list-disc pl-6 text-sm">{lesson.learning_objectives.map((o) => <li key={o}>{o}</li>)}</ul>
        <LessonContent blocks={lesson.blocks as ContentBlock[]} />
        {cited.length > 0 && (<div><p className="font-semibold">{t('review.referencesTitle')}</p><ul className="list-disc pl-6">{cited.map((c) => <li key={c}>{c}</li>)}</ul></div>)}
        <div className="space-y-3 border-t pt-3">
          <p className="font-semibold">{t('review.quizPreview')}: {lesson.quiz.title}</p>
          {lesson.quiz.questions.map((q, i) => (
            <div key={i}>
              <p className="font-medium">{i + 1}. {q.text}</p>
              <ul className="pl-6">
                {q.options.map((o, k) => (
                  <li key={k}>{q.correct_index === k ? <span className="font-semibold">✓ {o} <span className="text-sm font-normal">({t('review.correct')})</span></span> : <span>○ {o}</span>}</li>
                ))}
              </ul>
              <p className="pl-6 text-sm text-slate-700">{q.explanation}</p>
            </div>
          ))}
        </div>
      </article>
    </section>
  );
}

export function DraftReview({ initial, modules }: { initial: Draft; modules: { slug: string; name: string }[] }) {
  const t = useTranslations('admin');
  const router = useRouter();
  const [draft, setDraft] = useState<Draft>(initial);
  const [editing, setEditing] = useState(false);
  const [busy, setBusy] = useState<'save' | 'approve' | 'reject' | 'publish' | null>(null);
  const [error, setError] = useState<AdminError | null>(null);
  const [notice, setNotice] = useState('');
  const [moduleSlug, setModuleSlug] = useState('');
  const [lessonSlug, setLessonSlug] = useState(initial.topic.replace(/_/g, '-'));
  const [order, setOrder] = useState('');
  const [formError, setFormError] = useState('');
  const [lessonId, setLessonId] = useState<string | null>(initial.published_lesson_id);

  function fail(code: AdminError) {
    if (code === 'unauthorized') router.push('/login');
    setError(code);
  }
  async function run<T>(kind: NonNullable<typeof busy>, fn: () => Promise<{ ok: true; data: T } | { ok: false; code: AdminError }>, done: (d: T) => void) {
    if (busy) return;
    setBusy(kind); setError(null); setNotice('');
    const result = await fn();
    setBusy(null);
    if (!result.ok) return fail(result.code);
    done(result.data);
  }

  const status = draft.status;
  const canEdit = EDITABLE.includes(status) && draft.content !== null;

  function onPublish(e: React.FormEvent) {
    e.preventDefault();
    if (!moduleSlug) return setFormError(t('review.moduleRequired'));
    if (!SLUG_RE.test(lessonSlug)) return setFormError(t('review.slugInvalid'));
    const n = order.trim() === '' ? undefined : Number(order);
    if (n !== undefined && (!Number.isInteger(n) || n < 1 || n > 1000)) return setFormError(t('errors.invalid'));
    setFormError('');
    void run('publish', () => publishDraft(draft.id, { module_slug: moduleSlug, lesson_slug: lessonSlug, ...(n === undefined ? {} : { order: n }) }),
      (d) => { setDraft({ ...draft, status: 'published', published_lesson_id: d.lesson_id }); setLessonId(d.lesson_id); setNotice(t('review.publishedOk')); });
  }

  const dt = 'text-sm text-slate-600';
  const btn = 'rounded-md border border-slate-400 px-4 py-2 font-medium hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:opacity-60';
  const primary = 'rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:opacity-60';
  return (
    <div className="space-y-6">
      <div>
        <Link href="/admin/content" className="text-sm font-medium text-brand underline"><span aria-hidden="true">← </span>{t('review.back')}</Link>
        <h1 className="text-2xl font-bold">{draft.title ?? draft.topic}</h1>
        <div className="flex flex-wrap items-center gap-3 pt-1">
          <StatusBadge status={status} />
          <span className="text-sm text-slate-700">{t(`statusHelp.${status}`)}</span>
        </div>
      </div>

      <div role="status" className="font-medium text-green-900" aria-live="polite">{notice && <>✓ {notice}</>}</div>
      <FormAlert message={error ? t(`errors.${error}`) : undefined} />

      {status === 'failed' && (
        <section aria-labelledby="rev-failed" className="rounded-md border border-red-700 bg-red-50 p-4">
          <h2 id="rev-failed" className="font-semibold">{t('review.failedTitle')}</h2>
          <p>{draft.error_code && t.has(`failure.${draft.error_code}`) ? t(`failure.${draft.error_code}`) : draft.error_code}</p>
        </section>
      )}

      {status !== 'failed' && <IssueList issues={draft.issues} />}

      {draft.raw_output && (
        <details className="rounded-md border border-slate-300 p-3">
          <summary className="cursor-pointer font-medium">{t('review.rawTitle')}</summary>
          <p className="mt-1 text-sm text-slate-700">{t('review.rawHint')}</p>
          <pre className="mt-2 max-h-80 overflow-auto whitespace-pre-wrap break-words text-xs">{draft.raw_output}</pre>
        </details>
      )}

      {draft.content && !editing && <LessonPreview lesson={draft.content} sources={draft.approved_sources} />}
      {draft.content && editing && (
        <LessonEditor lesson={draft.content} sources={draft.approved_sources} saving={busy === 'save'} onCancel={() => setEditing(false)}
          onSave={(lesson) => void run('save', () => saveDraft(draft.id, lesson), (d) => { setDraft(d); setEditing(false); setNotice(t('review.saved')); })} />
      )}

      {!editing && (
        <div className="flex flex-wrap gap-3">
          {canEdit && <button type="button" className={btn} disabled={busy !== null} onClick={() => { setEditing(true); setNotice(''); }}>{t('review.edit')}</button>}
          {status === 'ready_for_review' && (
            <button type="button" className={primary} disabled={busy !== null}
              onClick={() => void run('approve', () => approveDraft(draft.id), (d) => { setDraft(d); setNotice(t('review.approved')); })}>
              {busy === 'approve' ? t('review.approving') : t('review.approve')}
            </button>
          )}
          {(status === 'ready_for_review' || status === 'invalid' || status === 'approved') && (
            <button type="button" className={btn} disabled={busy !== null}
              onClick={() => void run('reject', () => rejectDraft(draft.id), (d) => { setDraft(d); setNotice(t('review.rejected')); })}>
              {busy === 'reject' ? t('review.rejecting') : t('review.reject')}
            </button>
          )}
        </div>
      )}

      {status === 'approved' && !editing && (
        <form onSubmit={onPublish} noValidate className="space-y-3 rounded-md border border-slate-300 p-4">
          <h2 className="text-lg font-semibold">{t('review.publishTitle')}</h2>
          <p className="text-sm text-slate-700">{t('review.publishIntro')}</p>
          <div>
            <label htmlFor="pub-module" className="block font-medium">{t('review.module')}</label>
            <select id="pub-module" value={moduleSlug} onChange={(e) => setModuleSlug(e.target.value)} className="mt-1 w-full rounded-md border border-slate-400 p-2">
              <option value="">{t('review.modulePlaceholder')}</option>
              {modules.map((m) => <option key={m.slug} value={m.slug}>{m.name}</option>)}
            </select>
          </div>
          <div>
            <label htmlFor="pub-slug" className="block font-medium">{t('review.lessonSlug')}</label>
            <input id="pub-slug" value={lessonSlug} onChange={(e) => setLessonSlug(e.target.value)} aria-describedby="pub-slug-hint" className="mt-1 w-full rounded-md border border-slate-400 p-2" />
            <p id="pub-slug-hint" className="text-sm text-slate-700">{t('review.slugHint')}</p>
          </div>
          <div>
            <label htmlFor="pub-order" className="block font-medium">{t('review.order')}</label>
            <input id="pub-order" inputMode="numeric" value={order} onChange={(e) => setOrder(e.target.value)} className="mt-1 w-32 rounded-md border border-slate-400 p-2" />
          </div>
          {formError && <p role="alert" className="font-medium text-red-800">⚠ {formError}</p>}
          <button type="submit" className={primary} disabled={busy !== null}>{busy === 'publish' ? t('review.publishing') : t('review.publish')}</button>
        </form>
      )}

      {status === 'published' && lessonId && (
        <p><Link href={`/learn/lessons/${lessonId}`} className="font-semibold text-brand underline">{t('review.viewLesson')}</Link></p>
      )}

      <details className="rounded-md border border-slate-300 p-3">
        <summary className="cursor-pointer font-medium">{t('review.provenance')}</summary>
        <dl className="mt-2 grid gap-2 sm:grid-cols-2">
          {([
            ['provider', draft.provider], ['model', draft.model ?? '—'], ['promptVersion', draft.prompt_version], ['promptHash', draft.prompt_hash.slice(0, 12)],
            ['schemaVersion', draft.schema_version], ['attempts', String(draft.attempts)],
            ['tokens', `${draft.input_tokens ?? '—'} / ${draft.output_tokens ?? '—'}`], ['createdAt', new Date(draft.created_at).toLocaleString()],
          ] as const).map(([k, v]) => (<div key={k}><dt className={dt}>{t(`review.${k}`)}</dt><dd className="font-medium">{v}</dd></div>))}
        </dl>
        <h3 className="mt-3 font-semibold">{t('review.requestTitle')}</h3>
        <dl className="grid gap-2 sm:grid-cols-2">
          <div><dt className={dt}>{t('review.topic')}</dt><dd className="font-medium">{draft.topic}</dd></div>
          <div><dt className={dt}>{t('review.level')}</dt><dd className="font-medium">{t(`levels.${draft.level}`)}</dd></div>
          <div><dt className={dt}>{t('review.language')}</dt><dd className="font-medium">{t(`languages.${draft.language}`)}</dd></div>
        </dl>
        <p className={`${dt} mt-2`}>{t('review.objectives')}</p>
        <ul className="list-disc pl-6">{draft.learning_objectives.map((o) => <li key={o}>{o}</li>)}</ul>
        {draft.approved_sources.length > 0 && (<><p className={`${dt} mt-2`}>{t('review.sources')}</p><ul className="list-disc pl-6">{draft.approved_sources.map((s) => <li key={s.id}>{s.id}: {s.title}</li>)}</ul></>)}
      </details>
    </div>
  );
}
