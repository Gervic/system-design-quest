'use client';

import { useLocale, useTranslations } from 'next-intl';
import { Link, routing, usePathname } from '@/i18n/routing';

const NAMES: Record<string, string> = { en: 'English', 'pt-BR': 'Português (Brasil)' };

export function LanguageSwitcher() {
  const t = useTranslations('common');
  const locale = useLocale();
  const pathname = usePathname();
  return (
    <nav aria-label={t('language')}>
      <ul className="flex gap-3 text-sm">
        {routing.locales.map((l) => (
          <li key={l}>
            <Link
              href={pathname}
              locale={l}
              lang={l}
              hrefLang={l}
              aria-current={l === locale ? 'true' : undefined}
              className="rounded px-1 underline-offset-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand aria-[current=true]:font-bold aria-[current=true]:underline"
            >
              {NAMES[l]}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
