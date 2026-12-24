'use client';

import { useTranslations } from 'next-intl';
import { useState } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { useRouter } from '@/i18n/routing';
import { createProject } from '@/lib/builder/client';
import { GUIDED_START } from '@/lib/builder/templates';

type Props = { label: string; missionId?: string; missionSlug?: string; primary?: boolean };

export function CreateProjectButton({ label, missionId, missionSlug, primary = true }: Props) {
  const t = useTranslations('builder');
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string>();

  async function onClick() {
    if (pending) return;
    setPending(true);
    setError(undefined);
    const result = await createProject({
      title: t('defaultTitle'),
      ...(missionId ? { mission_id: missionId } : {}),
      // Level 1 — Guided Building starts from a partially assembled architecture.
      ...(missionSlug && GUIDED_START[missionSlug] ? { architecture: GUIDED_START[missionSlug] } : {}),
    });
    if (result.ok) {
      router.push(`/builder/${result.data.id}`);
      return;
    }
    setPending(false);
    if (result.code === 'unauthorized') router.push('/login');
    else setError(t(`errors.${result.code}`));
  }

  return (
    <div className="space-y-2">
      <FormAlert message={error} />
      <button
        type="button"
        onClick={onClick}
        disabled={pending}
        className={`rounded-md px-4 py-2 font-semibold focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:opacity-60 ${
          primary ? 'bg-brand text-white hover:bg-brand-dark' : 'border border-slate-400 hover:bg-slate-100'
        }`}
      >
        {pending ? t('creating') : label}
      </button>
    </div>
  );
}
