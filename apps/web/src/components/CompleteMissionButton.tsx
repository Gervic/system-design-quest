'use client';

import { useTranslations } from 'next-intl';
import { useState } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { useRouter } from '@/i18n/routing';
import { completeMission } from '@/lib/learning/client';

type Props = { missionId: string; completed: boolean; canComplete: boolean };

export function CompleteMissionButton({ missionId, completed, canComplete }: Props) {
  const t = useTranslations('missions');
  const tl = useTranslations('learn');
  const tp = useTranslations('progress.achievementItems');
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string>();
  const [done, setDone] = useState(completed);
  const [message, setMessage] = useState<string>();

  async function onClick() {
    if (pending) return;
    setPending(true);
    setError(undefined);
    const result = await completeMission(missionId);
    setPending(false);
    if (!result.ok) {
      if (result.code === 'unauthorized') router.push('/login');
      else setError(tl(`errors.${result.code}`));
      return;
    }
    const names = result.data.new_achievements.map((code) => (tp.has(`${code}.name`) ? tp(`${code}.name`) : code));
    setMessage(
      [
        result.data.xp_awarded > 0 ? t('completed', { xp: result.data.xp_awarded }) : t('alreadyCompleted'),
        names.length > 0 ? t('newAchievements', { names: names.join(', ') }) : '',
      ]
        .filter(Boolean)
        .join(' '),
    );
    setDone(true);
    router.refresh();
  }

  if (done) {
    return (
      <p role="status" className="font-medium text-green-800">
        <span aria-hidden="true">✓ </span>
        {message ?? t('alreadyCompleted')}
      </p>
    );
  }
  return (
    <div className="space-y-2">
      <FormAlert message={error} />
      <button
        type="button"
        onClick={onClick}
        disabled={pending || !canComplete}
        className="rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {pending ? t('completing') : t('complete')}
      </button>
      {!canComplete && <p className="text-sm text-slate-700">{t('lockedHint')}</p>}
    </div>
  );
}
