import { getTranslations, setRequestLocale } from 'next-intl/server';
import { ForgotPasswordForm } from '@/components/ForgotPasswordForm';
import { Link } from '@/i18n/routing';

export default async function ForgotPasswordPage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const t = await getTranslations('auth');
  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-2xl font-bold">{t('forgot.title')}</h1>
      <p className="text-slate-700">{t('forgot.intro')}</p>
      <ForgotPasswordForm />
      <p className="text-sm">
        <Link href="/login" className="font-medium text-brand underline">
          {t('forgot.back')}
        </Link>
      </p>
    </div>
  );
}
