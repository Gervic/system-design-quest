import { useTranslations } from 'next-intl';
import { Link } from '@/i18n/routing';

/** Rendered inside the locale layout (which already provides <html>), for notFound() thrown by pages. */
export default function LocaleNotFound() {
  const t = useTranslations('common.notFound');
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">{t('title')}</h1>
      <p>{t('body')}</p>
      <Link href="/" className="inline-block font-semibold text-brand underline focus:outline-none focus-visible:ring-2 focus-visible:ring-brand">
        {t('home')}
      </Link>
    </div>
  );
}
