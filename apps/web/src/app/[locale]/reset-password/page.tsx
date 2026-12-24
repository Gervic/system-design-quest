import type { Metadata } from 'next';
import { getTranslations, setRequestLocale } from 'next-intl/server';
import { ResetPasswordForm } from '@/components/ResetPasswordForm';
import { Link } from '@/i18n/routing';

// The token travels in the URL: do not leak it to other sites through the Referer header.
export const metadata: Metadata = { referrer: 'no-referrer', robots: { index: false } };

export default async function ResetPasswordPage({
  params: { locale },
  searchParams,
}: {
  params: { locale: string };
  searchParams: { token?: string };
}) {
  setRequestLocale(locale);
  const t = await getTranslations('auth');
  const token = typeof searchParams.token === 'string' ? searchParams.token : '';
  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-2xl font-bold">{t('reset.title')}</h1>
      {token ? (
        <ResetPasswordForm token={token} />
      ) : (
        <div className="space-y-3">
          <p role="alert" className="rounded-md border border-red-700 bg-red-50 p-3 text-sm font-medium text-red-800">
            {t('errors.invalid_token')}
          </p>
          <Link href="/forgot-password" className="inline-block font-medium text-brand underline">
            {t('reset.requestNew')}
          </Link>
        </div>
      )}
    </div>
  );
}
