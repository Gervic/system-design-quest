'use client';

import { useTranslations } from 'next-intl';
import { useState } from 'react';
import { resendVerification } from '@/lib/auth/client';

/** Shown on the dashboard until the address is confirmed. Not a gate: learning works without it. */
export function VerifyEmailBanner() {
  const t = useTranslations('auth.verify');
  const [state, setState] = useState<'idle' | 'sending' | 'sent' | 'rate_limited' | 'error'>('idle');

  async function resend() {
    if (state === 'sending') return;
    setState('sending');
    const result = await resendVerification();
    setState(result.ok ? 'sent' : result.code === 'rate_limited' ? 'rate_limited' : 'error');
  }

  return (
    <div role="region" aria-label={t('bannerLabel')} className="space-y-2 rounded-md border border-amber-700 bg-amber-50 p-3 text-sm text-amber-950">
      <p>
        <span aria-hidden="true">✉ </span>
        {t('banner')}
      </p>
      {state === 'sent' ? (
        <p role="status" className="font-medium">{t('resent')}</p>
      ) : (
        <button
          type="button"
          onClick={resend}
          disabled={state === 'sending'}
          className="font-medium underline focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:opacity-60"
        >
          {state === 'sending' ? t('resending') : t('resend')}
        </button>
      )}
      {(state === 'rate_limited' || state === 'error') && (
        <p role="alert" className="font-medium text-red-800">{state === 'rate_limited' ? t('rateLimited') : t('resendFailed')}</p>
      )}
    </div>
  );
}
