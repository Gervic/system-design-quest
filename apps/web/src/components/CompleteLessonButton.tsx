'use client';

import { useTranslations } from 'next-intl';
import { useState } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { useRouter } from '@/i18n/routing';
import { completeLesson } from '@/lib/learning/client';

type Props = { lessonId: string; completed: boolean };

export function CompleteLessonButton({ lessonId, completed }: Props) {
  const t = useTranslations('learn');
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string>();
  const [xp, setXp] = useState<number | null>(null);
  const [done, setDone] = useState(completed);

  async function onClick() {
    if (pending) return;
    setPending(true);
    setError(undefined);
    const result = await completeLesson(lessonId);
    setPending(false);
    if (!result.ok) {
      if (result.code === 'unauthorized') router.push('/login');
      else setError(t(`errors.${result.code}`));
      return;
    }
    setXp(result.data.xp_awarded);
    setDone(true);
    router.refresh();
  }

  if (done) {
    return (
      <p role="status" className="font-medium text-green-800">
        <span aria-hidden="true">✓ </span>
        {xp ? t('complete.xp', { xp }) : t('complete.alreadyDone')}
      </p>
    );
  }
  return (
    <div className="space-y-2">
      <FormAlert message={error} />
      <button
        type="button"
        onClick={onClick}
        disabled={pending}
        className="rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:opacity-60"
      >
        {pending ? t('complete.pending') : t('complete.button')}
      </button>
    </div>
  );
}
