'use client';

import { useTranslations } from 'next-intl';
import { useRef, useState } from 'react';
import type { ApprovedSource, Block, GeneratedLesson, QuizQuestion } from '@/lib/admin/types';

type UBlock = Block & { uid: number };
type UQuestion = QuizQuestion & { uid: number };
type Draft = { title: string; objectives: { uid: number; text: string }[]; blocks: UBlock[]; quizTitle: string; questions: UQuestion[]; references: string[] };

const BLOCK_TYPES = ['heading', 'paragraph', 'list', 'callout', 'glossary'] as const;
const EMPTY: Record<(typeof BLOCK_TYPES)[number], Block> = {
  heading: { type: 'heading', text: '' }, paragraph: { type: 'paragraph', text: '' }, list: { type: 'list', items: [''] },
  callout: { type: 'callout', variant: 'note', text: '' }, glossary: { type: 'glossary', term: '', definition: '' },
};

/** Pure: strips editor-only ids so what is saved matches the backend contract exactly. */
export function toLesson(d: Draft): GeneratedLesson {
  const blocks = d.blocks.map(({ uid: _u, ...b }) => (b.type === 'list' ? { ...b, items: b.items.map((i) => i.trim()).filter(Boolean) } : b)) as Block[];
  return {
    title: d.title.trim(), learning_objectives: d.objectives.map((o) => o.text.trim()).filter(Boolean), blocks,
    quiz: { title: d.quizTitle.trim(), questions: d.questions.map(({ uid: _u, ...q }) => q) }, references: d.references,
  };
}

export function LessonEditor({ lesson, sources, saving, onSave, onCancel }: {
  lesson: GeneratedLesson; sources: ApprovedSource[]; saving: boolean; onSave: (l: GeneratedLesson) => void; onCancel: () => void;
}) {
  const t = useTranslations('admin');
  const uid = useRef(0);
  const next = () => ++uid.current;
  const [d, setD] = useState<Draft>(() => ({
    title: lesson.title,
    objectives: lesson.learning_objectives.map((text) => ({ uid: next(), text })),
    blocks: lesson.blocks.map((b) => ({ ...b, uid: next() })),
    quizTitle: lesson.quiz.title,
    questions: lesson.quiz.questions.map((q) => ({ ...q, options: [...q.options], uid: next() })),
    references: [...lesson.references],
  }));
  const [addType, setAddType] = useState<(typeof BLOCK_TYPES)[number]>('paragraph');

  const patchBlock = (id: number, patch: Partial<Block>) => setD((p) => ({ ...p, blocks: p.blocks.map((b) => (b.uid === id ? ({ ...b, ...patch } as UBlock) : b)) }));
  const patchQ = (id: number, fn: (q: UQuestion) => UQuestion) => setD((p) => ({ ...p, questions: p.questions.map((q) => (q.uid === id ? fn(q) : q)) }));
  const move = (i: number, dir: -1 | 1) => setD((p) => {
    const blocks = [...p.blocks];
    const j = i + dir;
    if (j < 0 || j >= blocks.length) return p;
    [blocks[i], blocks[j]] = [blocks[j], blocks[i]];
    return { ...p, blocks };
  });

  const input = 'mt-1 w-full rounded-md border border-slate-400 p-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand';
  const btn = 'rounded-md border border-slate-400 px-3 py-1 text-sm font-medium hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:opacity-50';

  return (
    <form onSubmit={(e) => { e.preventDefault(); if (!saving) onSave(toLesson(d)); }} className="space-y-6" noValidate>
      <div>
        <label htmlFor="ed-title" className="block font-medium">{t('editor.title')}</label>
        <input id="ed-title" maxLength={120} value={d.title} onChange={(e) => setD({ ...d, title: e.target.value })} className={input} />
      </div>

      <fieldset className="space-y-2">
        <legend className="font-medium">{t('editor.objectives')}</legend>
        {d.objectives.map((o, i) => (
          <div key={o.uid} className="flex items-center gap-2">
            <label className="sr-only" htmlFor={`ed-obj-${o.uid}`}>{t('editor.objectiveN', { n: i + 1 })}</label>
            <input id={`ed-obj-${o.uid}`} value={o.text} className="w-full rounded-md border border-slate-400 p-2"
              onChange={(e) => setD((p) => ({ ...p, objectives: p.objectives.map((x) => (x.uid === o.uid ? { ...x, text: e.target.value } : x)) }))} />
            {d.objectives.length > 1 && (
              <button type="button" className={btn} aria-label={t('editor.removeObjective', { n: i + 1 })}
                onClick={() => setD((p) => ({ ...p, objectives: p.objectives.filter((x) => x.uid !== o.uid) }))}>✕</button>
            )}
          </div>
        ))}
        {d.objectives.length < 5 && (
          <button type="button" className={btn} onClick={() => setD((p) => ({ ...p, objectives: [...p.objectives, { uid: next(), text: '' }] }))}>+ {t('editor.addObjective')}</button>
        )}
      </fieldset>

      <section aria-labelledby="ed-blocks" className="space-y-3">
        <h3 id="ed-blocks" className="font-medium">{t('editor.blocks')}</h3>
        {d.blocks.map((b, i) => (
          <fieldset key={b.uid} className="space-y-2 rounded-md border border-slate-300 p-3">
            <legend className="px-1 text-sm font-semibold">{t('editor.blockN', { n: i + 1, type: t(`editor.blockTypes.${b.type}`) })}</legend>
            {(b.type === 'heading' || b.type === 'paragraph' || b.type === 'callout') && (
              <>
                {b.type === 'callout' && (
                  <div>
                    <label htmlFor={`ed-v-${b.uid}`} className="block text-sm">{t('editor.variant')}</label>
                    <select id={`ed-v-${b.uid}`} value={b.variant} onChange={(e) => patchBlock(b.uid, { variant: e.target.value as 'analogy' | 'note' | 'example' })} className={input}>
                      {(['analogy', 'note', 'example'] as const).map((v) => <option key={v} value={v}>{t(`editor.variants.${v}`)}</option>)}
                    </select>
                  </div>
                )}
                <label htmlFor={`ed-t-${b.uid}`} className="block text-sm">{t('editor.text')}</label>
                <textarea id={`ed-t-${b.uid}`} rows={b.type === 'heading' ? 1 : 4} maxLength={b.type === 'heading' ? 200 : b.type === 'callout' ? 1000 : 1500}
                  value={b.text} onChange={(e) => patchBlock(b.uid, { text: e.target.value })} className={input} />
              </>
            )}
            {b.type === 'list' && (
              <>
                <label htmlFor={`ed-l-${b.uid}`} className="block text-sm">{t('editor.items')}</label>
                <textarea id={`ed-l-${b.uid}`} rows={4} value={b.items.join('\n')} onChange={(e) => patchBlock(b.uid, { items: e.target.value.split('\n') })} className={input} />
              </>
            )}
            {b.type === 'glossary' && (
              <>
                <label htmlFor={`ed-g1-${b.uid}`} className="block text-sm">{t('editor.term')}</label>
                <input id={`ed-g1-${b.uid}`} maxLength={80} value={b.term} onChange={(e) => patchBlock(b.uid, { term: e.target.value })} className={input} />
                <label htmlFor={`ed-g2-${b.uid}`} className="block text-sm">{t('editor.definition')}</label>
                <textarea id={`ed-g2-${b.uid}`} rows={2} maxLength={400} value={b.definition} onChange={(e) => patchBlock(b.uid, { definition: e.target.value })} className={input} />
              </>
            )}
            <div className="flex flex-wrap gap-2">
              <button type="button" className={btn} disabled={i === 0} aria-label={t('editor.moveUp', { n: i + 1 })} onClick={() => move(i, -1)}>↑</button>
              <button type="button" className={btn} disabled={i === d.blocks.length - 1} aria-label={t('editor.moveDown', { n: i + 1 })} onClick={() => move(i, 1)}>↓</button>
              <button type="button" className={btn} aria-label={t('editor.removeBlock', { n: i + 1 })} onClick={() => setD((p) => ({ ...p, blocks: p.blocks.filter((x) => x.uid !== b.uid) }))}>✕</button>
            </div>
          </fieldset>
        ))}
        <div className="flex flex-wrap items-center gap-2">
          <label htmlFor="ed-add-type" className="text-sm">{t('editor.addBlockType')}</label>
          <select id="ed-add-type" value={addType} onChange={(e) => setAddType(e.target.value as (typeof BLOCK_TYPES)[number])} className="rounded-md border border-slate-400 p-1">
            {BLOCK_TYPES.map((ty) => <option key={ty} value={ty}>{t(`editor.blockTypes.${ty}`)}</option>)}
          </select>
          <button type="button" className={btn} onClick={() => setD((p) => ({ ...p, blocks: [...p.blocks, { ...EMPTY[addType], uid: next() } as UBlock] }))}>+ {t('editor.addBlock')}</button>
        </div>
      </section>

      <section aria-labelledby="ed-quiz" className="space-y-3">
        <h3 id="ed-quiz" className="font-medium">{t('editor.quiz')}</h3>
        <div>
          <label htmlFor="ed-quiz-title" className="block text-sm">{t('editor.quizTitle')}</label>
          <input id="ed-quiz-title" maxLength={120} value={d.quizTitle} onChange={(e) => setD({ ...d, quizTitle: e.target.value })} className={input} />
        </div>
        {d.questions.map((q, qi) => (
          <fieldset key={q.uid} className="space-y-2 rounded-md border border-slate-300 p-3">
            <legend className="px-1 text-sm font-semibold">{t('editor.questionN', { n: qi + 1 })}</legend>
            <label htmlFor={`ed-q-${q.uid}`} className="block text-sm">{t('editor.questionText')}</label>
            <textarea id={`ed-q-${q.uid}`} rows={2} maxLength={400} value={q.text} onChange={(e) => patchQ(q.uid, (x) => ({ ...x, text: e.target.value }))} className={input} />
            <label htmlFor={`ed-qt-${q.uid}`} className="block text-sm">{t('editor.questionType')}</label>
            <select id={`ed-qt-${q.uid}`} value={q.type} className={input}
              onChange={(e) => patchQ(q.uid, (x) => {
                const type = e.target.value as QuizQuestion['type'];
                const options = type === 'true_false' ? x.options.slice(0, 2) : x.options;
                while (type === 'true_false' && options.length < 2) options.push('');
                return { ...x, type, options, correct_index: Math.min(x.correct_index, options.length - 1) };
              })}>
              <option value="multiple_choice">{t('editor.multiple_choice')}</option>
              <option value="true_false">{t('editor.true_false')}</option>
            </select>
            <div role="radiogroup" aria-label={t('editor.questionN', { n: qi + 1 })} className="space-y-2">
              {q.options.map((opt, oi) => (
                <div key={oi} className="flex items-center gap-2">
                  <input type="radio" name={`ed-correct-${q.uid}`} checked={q.correct_index === oi} aria-label={t('editor.optionCorrect', { n: oi + 1 })}
                    onChange={() => patchQ(q.uid, (x) => ({ ...x, correct_index: oi }))} />
                  <label className="sr-only" htmlFor={`ed-o-${q.uid}-${oi}`}>{t('editor.option', { n: oi + 1 })}</label>
                  <input id={`ed-o-${q.uid}-${oi}`} value={opt} className="w-full rounded-md border border-slate-400 p-2"
                    onChange={(e) => patchQ(q.uid, (x) => ({ ...x, options: x.options.map((o, k) => (k === oi ? e.target.value : o)) }))} />
                  {q.type === 'multiple_choice' && q.options.length > 2 && (
                    <button type="button" className={btn} aria-label={t('editor.removeOption', { n: oi + 1 })}
                      onClick={() => patchQ(q.uid, (x) => ({ ...x, options: x.options.filter((_, k) => k !== oi), correct_index: x.correct_index === oi ? 0 : x.correct_index > oi ? x.correct_index - 1 : x.correct_index }))}>✕</button>
                  )}
                </div>
              ))}
            </div>
            {q.type === 'multiple_choice' && q.options.length < 5 && (
              <button type="button" className={btn} onClick={() => patchQ(q.uid, (x) => ({ ...x, options: [...x.options, ''] }))}>+ {t('editor.addOption')}</button>
            )}
            <label htmlFor={`ed-e-${q.uid}`} className="block text-sm">{t('editor.explanation')}</label>
            <textarea id={`ed-e-${q.uid}`} rows={2} maxLength={600} value={q.explanation} onChange={(e) => patchQ(q.uid, (x) => ({ ...x, explanation: e.target.value }))} className={input} />
            {d.questions.length > 1 && (
              <button type="button" className={btn} aria-label={t('editor.removeQuestion', { n: qi + 1 })}
                onClick={() => setD((p) => ({ ...p, questions: p.questions.filter((x) => x.uid !== q.uid) }))}>✕ {t('editor.removeQuestion', { n: qi + 1 })}</button>
            )}
          </fieldset>
        ))}
        {d.questions.length < 8 && (
          <button type="button" className={btn}
            onClick={() => setD((p) => ({ ...p, questions: [...p.questions, { uid: next(), text: '', type: 'multiple_choice', options: ['', ''], correct_index: 0, explanation: '' }] }))}>
            + {t('editor.addQuestion')}
          </button>
        )}
      </section>

      <fieldset className="space-y-1">
        <legend className="font-medium">{t('editor.references')}</legend>
        {sources.length === 0 && <p className="text-sm text-slate-700">{t('editor.noSources')}</p>}
        {sources.map((s) => (
          <label key={s.id} className="flex items-center gap-2">
            <input type="checkbox" checked={d.references.includes(s.id)}
              onChange={(e) => setD((p) => ({ ...p, references: e.target.checked ? [...p.references, s.id] : p.references.filter((r) => r !== s.id) }))} />
            {s.title}
          </label>
        ))}
      </fieldset>

      <div className="flex gap-3">
        <button type="submit" disabled={saving}
          className="rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:opacity-60">
          {saving ? t('review.saving') : t('review.save')}
        </button>
        <button type="button" onClick={onCancel} disabled={saving} className={`${btn} py-2`}>{t('review.cancelEdit')}</button>
      </div>
    </form>
  );
}
