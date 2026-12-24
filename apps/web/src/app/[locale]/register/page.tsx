import { getTranslations, setRequestLocale } from 'next-intl/server';
import { RegisterForm } from '@/components/RegisterForm';
import { Link } from '@/i18n/routing';

export default async function RegisterPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const t = await getTranslations('auth.register');
  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-2xl font-bold">{t('title')}</h1>
      <RegisterForm />
      <p className="text-sm">
        {t('hasAccount')}{' '}
        <Link href="/login" className="font-medium text-brand underline">
          {t('loginLink')}
        </Link>
      </p>
    </div>
  );
}
