'use client';

import { useLocale, useTranslations } from 'next-intl';
import { useState, type FormEvent } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { SubmitButton } from '@/components/SubmitButton';
import { TextField } from '@/components/TextField';
import { routing, useRouter } from '@/i18n/routing';
import { register, type RegisterInput } from '@/lib/auth/client';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const USERNAME_RE = /^[A-Za-z0-9_.-]{3,50}$/;
const LEVELS = ['beginner', 'intermediate', 'advanced'] as const;
const LANGUAGE_NAMES: Record<string, string> = { en: 'English', 'pt-BR': 'Português (Brasil)' };

type FieldErrors = { email?: string; username?: string; password?: string };

export function RegisterForm() {
  const t = useTranslations('auth');
  const locale = useLocale();
  const router = useRouter();
  const [pending, setPending] = useState(false);
  const [formError, setFormError] = useState<string>();
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const data = new FormData(event.currentTarget);
    const email = String(data.get('email') ?? '').trim();
    const username = String(data.get('username') ?? '').trim();
    const displayName = String(data.get('display_name') ?? '').trim();
    const password = String(data.get('password') ?? '');

    const errors: FieldErrors = {};
    if (!EMAIL_RE.test(email)) errors.email = t('errors.emailInvalid');
    if (!USERNAME_RE.test(username)) errors.username = t('errors.usernameInvalid');
    if (password.length < 8) errors.password = t('errors.passwordTooShort');
    setFieldErrors(errors);
    setFormError(undefined);
    if (Object.keys(errors).length > 0) return;

    const input: RegisterInput = {
      email,
      username,
      password,
      display_name: displayName || undefined,
      language: data.get('language') === 'pt-BR' ? 'pt-BR' : 'en',
      initial_knowledge_level: LEVELS.find((l) => l === data.get('level')) ?? 'beginner',
    };

    setPending(true);
    const result = await register(input);
    if (result.ok) {
      router.push('/dashboard');
      router.refresh();
      return;
    }
    if (result.code === 'email_taken') setFieldErrors({ email: t('errors.email_taken') });
    else if (result.code === 'username_taken') setFieldErrors({ username: t('errors.username_taken') });
    else setFormError(t(`errors.${result.code}`));
    setPending(false);
  }

  const selectClass =
    'block w-full rounded-md border border-slate-400 bg-white px-3 py-2 text-slate-900 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand';

  return (
    <form onSubmit={onSubmit} noValidate className="space-y-4" aria-busy={pending}>
      <FormAlert message={formError} />
      <TextField
        id="email"
        name="email"
        type="email"
        autoComplete="email"
        label={t('register.email')}
        error={fieldErrors.email}
      />
      <TextField
        id="username"
        name="username"
        autoComplete="username"
        label={t('register.username')}
        hint={t('register.usernameHint')}
        error={fieldErrors.username}
      />
      <TextField
        id="display_name"
        name="display_name"
        autoComplete="name"
        maxLength={255}
        label={t('register.displayName')}
      />
      <TextField
        id="password"
        name="password"
        type="password"
        autoComplete="new-password"
        maxLength={72}
        label={t('register.password')}
        hint={t('register.passwordHint')}
        error={fieldErrors.password}
      />
      <div className="space-y-1">
        <label htmlFor="language" className="block text-sm font-medium text-slate-800">
          {t('register.language')}
        </label>
        <select id="language" name="language" defaultValue={locale} className={selectClass}>
          {routing.locales.map((l) => (
            <option key={l} value={l} lang={l}>
              {LANGUAGE_NAMES[l]}
            </option>
          ))}
        </select>
      </div>
      <div className="space-y-1">
        <label htmlFor="level" className="block text-sm font-medium text-slate-800">
          {t('register.level')}
        </label>
        <select id="level" name="level" defaultValue="beginner" className={selectClass}>
          {LEVELS.map((l) => (
            <option key={l} value={l}>
              {t(`register.levels.${l}`)}
            </option>
          ))}
        </select>
      </div>
      <SubmitButton pending={pending}>{pending ? t('register.submitting') : t('register.submit')}</SubmitButton>
    </form>
  );
}
