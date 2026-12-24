import { render } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactElement } from 'react';
import en from '@/i18n/messages/en.json';
import ptBR from '@/i18n/messages/pt-BR.json';

export const messages = { en, 'pt-BR': ptBR };

export { push, refresh } from './routingMock';

export function renderWithIntl(ui: ReactElement, locale: 'en' | 'pt-BR' = 'en') {
  return render(
    <NextIntlClientProvider locale={locale} messages={messages[locale]}>
      {ui}
    </NextIntlClientProvider>,
  );
}

export function mockFetch(status: number, body: unknown) {
  const fn = vi.fn().mockResolvedValue(new Response(JSON.stringify(body), { status }));
  vi.stubGlobal('fetch', fn);
  return fn;
}
