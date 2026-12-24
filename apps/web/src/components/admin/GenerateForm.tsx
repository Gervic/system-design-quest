'use client';

import { useLocale, useTranslations } from 'next-intl';
import { useRef, useState } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { useRouter } from '@/i18n/routing';
import { generateDraft, type AdminError } from '@/lib/admin/client';
import type { ApprovedSource, ContentType, GenerationInput } from '@/lib/admin/types';

export const TOPIC_RE = /^[a-z0-9][a-z0-9_-]{1,99}$/;
const SOURCE_ID_RE = /^[A-Za-z0-9_-]{1,40}$/;
const TYPES = ['text', 'analogy', 'quiz', 'challenge'] as const;
const LEVELS = ['beginner', 'intermediate', 'advanced'] as const;
const MAX_OBJECTIVES = 5;
const MAX_SOURCES = 5;

type Row<T> = T & { uid: number };

export function validateGeneration(input: GenerationInput): 'topic' | 'objectives' | 'sources' | null {
  if (!TOPIC_RE.test(input.topic)) return 'topic';
  if (input.learning_objectives.some((o) => o.length < 5 || o.length > 200 || /[<>]/.test(o))) return 'objectives';
  if (input.approved_sources.some((s) => !SOURCE_ID_RE.test(s.id) || s.title.trim() === '' || (s.url && !/^https:\/\//.test(s.url)))) return 'sources';
  return null;
}

export function GenerateForm() {
  const t = useTranslations('admin');
  const locale = useLocale();
  const router = useRouter();
  const uid = useRef(0);
  const next = () => ++uid.current;
  const [topic, setTopic] = useState('');
  const [level, setLevel] = useState<GenerationInput['level']>('beginner');
  const [language, setLanguage] = useState<GenerationInput['language']>(locale === 'pt-BR' ? 'pt-BR' : 'en');
  const [objectives, setObjectives] = useState<Row<{ text: string }>[]>([{ uid: next(), text: '' }]);
  const [types, setTypes] = useState<ContentType[]>(['text', 'analogy', 'quiz']);
  const [sources, setSources] = useState<Row<ApprovedSource & { url: string }>[]>([]);
  const [invalid, setInvalid] = useState<'topic' | 'objectives' | 'sources' | 'types' | null>(null);
  const [error, setError] = useState<AdminError | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (busy) return;
    const input: GenerationInput = {
      topic: topic.trim(), level, language, content_types: types,
      learning_objectives: objectives.map((o) => o.text.trim()).filter(Boolean),
      approved_sources: sources.map((s) => ({ id: s.id.trim(), title: s.title.trim(), ...(s.url.trim() ? { url: s.url.trim() } : {}) })),
    };
    const problem = input.learning_objectives.length === 0 ? 'objectives' : types.length === 0 ? 'types' : validateGeneration(input);
    setInvalid(problem);
    if (problem) return;
    setBusy(true);
    setError(null);
    const result = await generateDraft(input);
    setBusy(false);
    if (!result.ok) {
      if (result.code === 'unauthorized') router.push('/login');
      setError(result.code);
      return;
    }
    // A failed generation is still a draft record: the review page explains what happened.
    router.push(`/admin/content/${result.data.id}`);
  }

  const field = 'mt-1 w-full rounded-md border border-slate-400 p-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand';
  const smallBtn = 'rounded-md border border-slate-400 px-3 py-1 text-sm font-medium hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:opacity-60';
  return (
    <form onSubmit={onSubmit} noValidate className="space-y-5 rounded-md border border-slate-300 p-4">
      <h2 className="text-xl font-semibold">{t('generate.title')}</h2>
      <fieldset disabled={busy} className="space-y-5">
        <div>
          <label htmlFor="gen-topic" className="block font-medium">{t('generate.topic')}</label>
          <input id="gen-topic" value={topic} onChange={(e) => setTopic(e.target.value)} className={field} autoComplete="off"
            aria-invalid={invalid === 'topic'} aria-describedby="gen-topic-hint" />
          <p id="gen-topic-hint" className={`text-sm ${invalid === 'topic' ? 'font-semibold text-red-800' : 'text-slate-700'}`}>
            {invalid === 'topic' ? `⚠ ${t('generate.validation.topic')}` : t('generate.topicHint')}
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="gen-level" className="block font-medium">{t('generate.level')}</label>
            <select id="gen-level" value={level} onChange={(e) => setLevel(e.target.value as GenerationInput['level'])} className={field}>
              {LEVELS.map((l) => <option key={l} value={l}>{t(`levels.${l}`)}</option>)}
            </select>
          </div>
          <div>
            <label htmlFor="gen-language" className="block font-medium">{t('generate.language')}</label>
            <select id="gen-language" value={language} onChange={(e) => setLanguage(e.target.value as GenerationInput['language'])} className={field}>
              {(['en', 'pt-BR'] as const).map((l) => <option key={l} value={l}>{t(`languages.${l}`)}</option>)}
            </select>
          </div>
        </div>

        <fieldset className="space-y-2">
          <legend className="font-medium">{t('generate.objectives')}</legend>
          <p id="gen-objectives-hint" className={`text-sm ${invalid === 'objectives' ? 'font-semibold text-red-800' : 'text-slate-700'}`}>
            {invalid === 'objectives' ? `⚠ ${t('generate.validation.objectives')} ` : ''}{t('generate.objectivesHint')}
          </p>
          {objectives.map((o, i) => (
            <div key={o.uid} className="flex items-center gap-2">
              <label className="sr-only" htmlFor={`gen-obj-${o.uid}`}>{t('generate.objectiveN', { n: i + 1 })}</label>
              <input id={`gen-obj-${o.uid}`} value={o.text} aria-describedby="gen-objectives-hint" aria-invalid={invalid === 'objectives'}
                onChange={(e) => setObjectives((prev) => prev.map((x) => (x.uid === o.uid ? { ...x, text: e.target.value } : x)))}
                placeholder={t('generate.objectiveN', { n: i + 1 })} className="w-full rounded-md border border-slate-400 p-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand" />
              {objectives.length > 1 && (
                <button type="button" className={smallBtn} aria-label={t('generate.removeObjective', { n: i + 1 })}
                  onClick={() => setObjectives((prev) => prev.filter((x) => x.uid !== o.uid))}>✕</button>
              )}
            </div>
          ))}
          {objectives.length < MAX_OBJECTIVES && (
            <button type="button" className={smallBtn} onClick={() => setObjectives((prev) => [...prev, { uid: next(), text: '' }])}>+ {t('generate.addObjective')}</button>
          )}
        </fieldset>

        <fieldset>
          <legend className="font-medium">{t('generate.contentTypes')}</legend>
          <div className="flex flex-wrap gap-4 pt-1">
            {TYPES.map((ty) => (
              <label key={ty} className="flex items-center gap-2">
                <input type="checkbox" checked={types.includes(ty)} onChange={(e) => setTypes((prev) => (e.target.checked ? [...prev, ty] : prev.filter((x) => x !== ty)))} />
                {t(`types.${ty}`)}
              </label>
            ))}
          </div>
        </fieldset>

        <fieldset className="space-y-2">
          <legend className="font-medium">{t('generate.sources')}</legend>
          <p className={`text-sm ${invalid === 'sources' ? 'font-semibold text-red-800' : 'text-slate-700'}`}>
            {invalid === 'sources' ? `⚠ ${t('generate.validation.sources')} ` : ''}{t('generate.sourcesHint')}
          </p>
          {sources.map((s, i) => (
            <div key={s.uid} className="grid items-end gap-2 sm:grid-cols-[8rem_1fr_1fr_auto]">
              {(['id', 'title', 'url'] as const).map((k) => (
                <div key={k}>
                  <label className="block text-sm" htmlFor={`gen-src-${s.uid}-${k}`}>
                    {t(k === 'id' ? 'generate.sourceId' : k === 'title' ? 'generate.sourceTitle' : 'generate.sourceUrl')}
                  </label>
                  <input id={`gen-src-${s.uid}-${k}`} value={s[k] ?? ''} className="w-full rounded-md border border-slate-400 p-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
                    onChange={(e) => setSources((prev) => prev.map((x) => (x.uid === s.uid ? { ...x, [k]: e.target.value } : x)))} />
                </div>
              ))}
              <button type="button" className={smallBtn} aria-label={t('generate.removeSource', { n: i + 1 })}
                onClick={() => setSources((prev) => prev.filter((x) => x.uid !== s.uid))}>✕</button>
            </div>
          ))}
          {sources.length < MAX_SOURCES && (
            <button type="button" className={smallBtn} onClick={() => setSources((prev) => [...prev, { uid: next(), id: '', title: '', url: '' }])}>+ {t('generate.addSource')}</button>
          )}
        </fieldset>
      </fieldset>

      <FormAlert message={error ? t(`errors.${error}`) : undefined} />
      <button type="submit" disabled={busy}
        className="rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60">
        {busy ? t('generate.submitting') : t('generate.submit')}
      </button>
      <p role="status" className="sr-only">{busy ? t('generate.submitting') : ''}</p>
    </form>
  );
}
