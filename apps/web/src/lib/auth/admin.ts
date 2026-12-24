import 'server-only';
import { notFound } from 'next/navigation';
import { redirect } from '@/i18n/routing';
import { backendMe } from './server';
import { getSessionToken } from './session';

/** Gate for admin pages: no session -> login; a signed-in non-admin sees "not found" (the area is not advertised).
 *  This is a display gate only: the backend re-checks the role on every admin request. */
export async function requireAdmin(locale: string) {
  const token = getSessionToken();
  const result = token ? await backendMe(token) : null;
  if (result === null || !result.ok) return redirect({ href: '/login', locale }) as never;
  if (!result.data.is_admin) notFound();
  return result.data;
}
