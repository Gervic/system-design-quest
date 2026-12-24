import type { ReactNode } from 'react';

export const push = vi.fn();
export const refresh = vi.fn();

export const routingMock = {
  routing: { locales: ['en', 'pt-BR'], defaultLocale: 'en' },
  useRouter: () => ({ push, refresh }),
  usePathname: () => '/',
  Link: ({ children, ...props }: { children: ReactNode }) => <a {...props}>{children}</a>,
};
