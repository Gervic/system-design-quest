import { getTranslations, setRequestLocale } from 'next-intl/server';
import { Link } from '@/i18n/routing';

export default async function HomePage({ params: { locale } }: { params: { locale: string } }) {
  setRequestLocale(locale);
  const t = await getTranslations('home');
  const button =
    'rounded-md px-4 py-2 font-semibold focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2';
  return (
    <div className="mx-auto max-w-md space-y-6">
      <h1 className="text-3xl font-bold">{t('title')}</h1>
      <p className="text-slate-700">{t('subtitle')}</p>
      <div className="flex gap-3">
        <Link href="/register" className={`${button} bg-brand text-white hover:bg-brand-dark`}>
          {t('register')}
        </Link>
        <Link href="/login" className={`${button} border border-slate-400 hover:bg-slate-100`}>
          {t('login')}
        </Link>
      </div>
    </div>
  );
}
