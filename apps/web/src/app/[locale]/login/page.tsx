import { getTranslations, setRequestLocale } from 'next-intl/server';
import { LoginForm } from '@/components/LoginForm';
import { Link } from '@/i18n/routing';

export default async function LoginPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const t = await getTranslations('auth.login');
  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-2xl font-bold">{t('title')}</h1>
      <LoginForm />
      <p className="text-sm">
        <Link href="/forgot-password" className="font-medium text-brand underline">
          {t('forgotLink')}
        </Link>
      </p>
      <p className="text-sm">
        {t('noAccount')}{' '}
        <Link href="/register" className="font-medium text-brand underline">
          {t('registerLink')}
        </Link>
      </p>
    </div>
  );
}
