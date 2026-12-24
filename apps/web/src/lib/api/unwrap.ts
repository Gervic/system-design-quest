import 'server-only';
import { notFound } from 'next/navigation';
import { redirect } from '@/i18n/routing';
import type { AuthedResult } from './authed';

/** Unwraps a result for a page: 401 -> login, 404 -> not found, anything else -> error boundary. */
export function unwrap<T>(result: AuthedResult<T>, locale: string): T {
  if (result.ok) return result.data;
  if (result.status === 401) return redirect({ href: '/login', locale }) as never;
  if (result.status === 404) notFound();
  throw new Error(`Backend request failed (${result.status})`);
}
