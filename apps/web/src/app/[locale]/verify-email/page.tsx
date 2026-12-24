import type { Metadata } from 'next';
import { getTranslations, setRequestLocale } from 'next-intl/server';
import { VerifyEmailStatus } from '@/components/VerifyEmailStatus';
import { Link } from '@/i18n/routing';

export const metadata: Metadata = { referrer: 'no-referrer', robots: { index: false } };

export default async function VerifyEmailPage({
  params: { locale },
  searchParams,
}: {
  params: { locale: string };
  searchParams: { token?: string };
}) {
  setRequestLocale(locale);
  const t = await getTranslations('auth.verify');
  const token = typeof searchParams.token === 'string' ? searchParams.token : '';
  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-2xl font-bold">{t('title')}</h1>
      {token ? (
        <VerifyEmailStatus token={token} />
      ) : (
        <div className="space-y-3">
          <p role="alert" className="font-medium text-red-800">{t('invalid')}</p>
          <Link href="/login" className="inline-block font-medium text-brand underline">{t('toLogin')}</Link>
        </div>
      )}
    </div>
  );
}
