'use client';

import { useTranslations } from 'next-intl';
import { useState, type FormEvent } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { SubmitButton } from '@/components/SubmitButton';
import { TextField } from '@/components/TextField';
import { useRouter } from '@/i18n/routing';
import { login } from '@/lib/auth/client';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function LoginForm() {
  const t = useTranslations('auth');
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [formError, setFormError] = useState<string>();
  const [fieldErrors, setFieldErrors] = useState<{ email?: string; password?: string }>({});

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const data = new FormData(event.currentTarget);
    const email = String(data.get('email') ?? '').trim();
    const password = String(data.get('password') ?? '');

    const errors: typeof fieldErrors = {};
    if (!EMAIL_RE.test(email)) errors.email = t('errors.emailInvalid');
    if (!password) errors.password = t('errors.passwordRequired');
    setFieldErrors(errors);
    setFormError(undefined);
    if (Object.keys(errors).length > 0) return;

    setPending(true);
    const result = await login(email, password);
    if (result.ok) {
      router.push('/dashboard');
      router.refresh();
      return;
    }
    setFormError(t(`errors.${result.code}`));
    setPending(false);
  }

  return (
    <form onSubmit={onSubmit} noValidate className="space-y-4" aria-busy={pending}>
      <FormAlert message={formError} />
      <TextField
        id="email"
        name="email"
        type="email"
        autoComplete="email"
        label={t('login.email')}
        error={fieldErrors.email}
      />
      <TextField
        id="password"
        name="password"
        type="password"
        autoComplete="current-password"
        label={t('login.password')}
        error={fieldErrors.password}
      />
      <SubmitButton pending={pending}>{pending ? t('login.submitting') : t('login.submit')}</SubmitButton>
    </form>
  );
}
