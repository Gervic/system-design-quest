'use client';

import { useTranslations } from 'next-intl';
import { useState, type FormEvent } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { SubmitButton } from '@/components/SubmitButton';
import { TextField } from '@/components/TextField';
import { forgotPassword } from '@/lib/auth/client';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function ForgotPasswordForm() {
  const t = useTranslations('auth');
  const [pending, setPending] = useState(false);
  const [sent, setSent] = useState(false);
  const [formError, setFormError] = useState<string>();
  const [emailError, setEmailError] = useState<string>();

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const email = String(new FormData(event.currentTarget).get('email') ?? '').trim();
    setFormError(undefined);
    if (!EMAIL_RE.test(email)) {
      setEmailError(t('errors.emailInvalid'));
      return;
    }
    setEmailError(undefined);
    setPending(true);
    const result = await forgotPassword(email);
    setPending(false);
    if (result.ok) setSent(true);
    else setFormError(t(`errors.${result.code}`));
  }

  // The same message whether or not the address has an account.
  if (sent) {
    return (
      <p role="status" className="rounded-md border border-green-700 bg-green-50 p-3 text-sm font-medium text-green-900">
        <span aria-hidden="true">✓ </span>
        {t('forgot.sent')}
      </p>
    );
  }

  return (
    <form onSubmit={onSubmit} noValidate className="space-y-4" aria-busy={pending}>
      <FormAlert message={formError} />
      <TextField id="email" name="email" type="email" autoComplete="email" label={t('login.email')} error={emailError} />
      <SubmitButton pending={pending}>{pending ? t('forgot.submitting') : t('forgot.submit')}</SubmitButton>
    </form>
  );
}
