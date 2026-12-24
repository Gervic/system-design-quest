vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { screen } from '@testing-library/react';
import LocaleNotFound from '@/app/[locale]/not-found';
import { renderWithIntl } from './helpers';

describe('LocaleNotFound', () => {
  it('renders a plain, localized page without its own <html> document', () => {
    const { container } = renderWithIntl(<LocaleNotFound />);
    expect(screen.getByRole('heading', { name: 'Page not found' })).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Go to the start page' })).toHaveAttribute('href', '/');
    expect(container.querySelector('html')).toBeNull();
  });

  it('is available in Portuguese', () => {
    renderWithIntl(<LocaleNotFound />, 'pt-BR');
    expect(screen.getByRole('heading', { name: 'Página não encontrada' })).toBeInTheDocument();
  });
});
