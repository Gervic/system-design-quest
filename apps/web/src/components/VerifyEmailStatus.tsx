'use client';

import { useTranslations } from 'next-intl';
import { useEffect, useRef, useState } from 'react';
import { Link } from '@/i18n/routing';
import { verifyEmail } from '@/lib/auth/client';

type State = 'verifying' | 'verified' | 'invalid' | 'unavailable';

/** Confirms the address when the page opens. It is a POST from the browser (not a GET), so link scanners that
 *  pre-fetch e-mail links cannot use up the single-use token. */
export function VerifyEmailStatus({ token }: { token: string }) {
  const t = useTranslations('auth.verify');
  const [state, setState] = useState<State>('verifying');
  const started = useRef(false); // React may run effects twice in development; the token works only once

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    void verifyEmail(token).then((result) => {
      if (result.ok) setState('verified');
      else setState(result.code === 'invalid_token' ? 'invalid' : 'unavailable');
    });
  }, [token]);

  return (
    <div className="space-y-3" role="status" aria-live="polite">
      <p className="font-medium">{t(state)}</p>
      {state !== 'verifying' && (
        <Link href={state === 'verified' ? '/dashboard' : '/login'} className="inline-block font-medium text-brand underline">
          {state === 'verified' ? t('continue') : t('toLogin')}
        </Link>
      )}
    </div>
  );
}
