'use client';

import { useTranslations } from 'next-intl';
import { useState, type FormEvent } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { SubmitButton } from '@/components/SubmitButton';
import { useRouter } from '@/i18n/routing';
import type { AttemptOut, QuizOut } from '@/lib/api/types';
import { submitAttempt } from '@/lib/learning/client';

export function QuizForm({ quiz }: { quiz: QuizOut }) {
  const t = useTranslations('learn');
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string>();
  const [attempt, setAttempt] = useState<AttemptOut | null>(null);
  const [chosen, setChosen] = useState<Record<string, string>>({});

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const data = new FormData(event.currentTarget);
    const answers: Record<string, string> = {};
    for (const q of quiz.questions) {
      const value = data.get(q.id);
      if (typeof value === 'string') answers[q.id] = value;
    }
    if (Object.keys(answers).length !== quiz.questions.length) {
      setError(t('quiz.unanswered'));
      return;
    }
    setError(undefined);
    setPending(true);
    const result = await submitAttempt(quiz.id, answers);
    setPending(false);
    if (!result.ok) {
      if (result.code === 'unauthorized') router.push('/login');
      else setError(t(`errors.${result.code}`));
      return;
    }
    setChosen(answers);
    setAttempt(result.data);
    router.refresh();
  }

  function retry() {
    setAttempt(null);
    setChosen({});
    setError(undefined);
  }

  const resultFor = (id: string) => attempt?.results.find((r) => r.question_id === id);
  const correctCount = attempt?.results.filter((r) => r.correct).length ?? 0;

  return (
    <form onSubmit={onSubmit} noValidate aria-busy={pending} className="space-y-6">
      <FormAlert message={error} />
      {quiz.questions.map((q, qi) => {
        const result = resultFor(q.id);
        return (
          <fieldset key={q.id} disabled={pending || attempt !== null} className="space-y-2">
            <legend className="font-medium">
              {qi + 1}. {q.text}
            </legend>
            {q.options.map((option, oi) => {
              const id = `${q.id}-${oi}`;
              const isChosen = chosen[q.id] === String(oi);
              const isCorrectOption = result?.correct_option === oi;
              return (
                <div key={id} className="flex items-start gap-2">
                  <input
                    type="radio"
                    id={id}
                    name={q.id}
                    value={oi}
                    className="mt-1 h-4 w-4 focus-visible:ring-2 focus-visible:ring-brand"
                  />
                  <label htmlFor={id}>
                    {option}
                    {result && isChosen && <span className="ml-2 text-sm text-slate-600">({t('quiz.yourAnswer')})</span>}
                    {result && isCorrectOption && (
                      <span className="ml-2 text-sm font-semibold text-green-800">
                        <span aria-hidden="true">✓ </span>
                        {t('quiz.correctAnswer')}
                      </span>
                    )}
                  </label>
                </div>
              );
            })}
            {result && (
              <div
                className={`rounded-md border p-3 text-sm ${result.correct ? 'border-green-700 bg-green-50' : 'border-red-700 bg-red-50'}`}
              >
                <p className="font-semibold">
                  <span aria-hidden="true">{result.correct ? '✓ ' : '✗ '}</span>
                  {result.correct ? t('quiz.correct') : t('quiz.incorrect')}
                </p>
                {result.explanation && <p>{result.explanation}</p>}
              </div>
            )}
          </fieldset>
        );
      })}
      {attempt ? (
        <div role="status" className="space-y-3">
          <p className="font-semibold">
            {attempt.passed
              ? t('quiz.passed', { correct: correctCount, total: attempt.results.length })
              : t('quiz.failed', { correct: correctCount, total: attempt.results.length })}
            {attempt.xp_awarded > 0 && <span className="ml-2 text-green-800">{t('quiz.xp', { xp: attempt.xp_awarded })}</span>}
          </p>
          {!attempt.passed && (
            <button
              type="button"
              onClick={retry}
              className="rounded-md border border-slate-400 px-4 py-2 font-medium hover:bg-slate-100 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
            >
              {t('quiz.tryAgain')}
            </button>
          )}
        </div>
      ) : (
        <SubmitButton pending={pending}>{pending ? t('quiz.submitting') : t('quiz.submit')}</SubmitButton>
      )}
    </form>
  );
}
