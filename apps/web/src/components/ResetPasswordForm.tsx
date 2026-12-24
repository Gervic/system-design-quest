'use client';

import { useTranslations } from 'next-intl';
import { useState, type FormEvent } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { SubmitButton } from '@/components/SubmitButton';
import { TextField } from '@/components/TextField';
import { Link } from '@/i18n/routing';
import { resetPassword } from '@/lib/auth/client';

export function ResetPasswordForm({ token }: { token: string }) {
  const t = useTranslations('auth');
  const [pending, setPending] = useState(false);
  const [done, setDone] = useState(false);
  const [formError, setFormError] = useState<string>();
  const [fieldErrors, setFieldErrors] = useState<{ password?: string; confirm?: string }>({});

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const data = new FormData(event.currentTarget);
    const password = String(data.get('password') ?? '');
    const confirm = String(data.get('confirm') ?? '');
    const errors: typeof fieldErrors = {};
    if (password.length < 8) errors.password = t('errors.passwordTooShort');
    if (confirm !== password) errors.confirm = t('errors.passwordMismatch');
    setFieldErrors(errors);
    setFormError(undefined);
    if (Object.keys(errors).length > 0) return;

    setPending(true);
    const result = await resetPassword(token, password);
    setPending(false);
    if (result.ok) setDone(true);
    else setFormError(t(`errors.${result.code}`));
  }

  if (done) {
    return (
      <div className="space-y-3">
        <p role="status" className="rounded-md border border-green-700 bg-green-50 p-3 text-sm font-medium text-green-900">
          <span aria-hidden="true">✓ </span>
          {t('reset.done')}
        </p>
        <Link href="/login" className="inline-block font-medium text-brand underline">
          {t('reset.loginLink')}
        </Link>
      </div>
    );
  }

  return (
    <form onSubmit={onSubmit} noValidate className="space-y-4" aria-busy={pending}>
      <FormAlert message={formError} />
      <TextField
        id="password"
        name="password"
        type="password"
        autoComplete="new-password"
        label={t('reset.newPassword')}
        hint={t('register.passwordHint')}
        error={fieldErrors.password}
      />
      <TextField
        id="confirm"
        name="confirm"
        type="password"
        autoComplete="new-password"
        label={t('reset.confirm')}
        error={fieldErrors.confirm}
      />
      <SubmitButton pending={pending}>{pending ? t('reset.submitting') : t('reset.submit')}</SubmitButton>
    </form>
  );
}
