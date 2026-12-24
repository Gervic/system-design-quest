import 'server-only';
import { getSessionToken } from '@/lib/auth/session';
import { API_V1 } from './backend';

export type AuthedResult<T> = { ok: true; data: T } | { ok: false; status: number; body?: unknown };

/** Calls the backend with the session cookie's token. status 0 = backend unreachable. */
export async function authedFetch<T>(path: string, init: RequestInit = {}): Promise<AuthedResult<T>> {
  const token = getSessionToken();
  if (!token) return { ok: false, status: 401 };
  let res: Response;
  try {
    res = await fetch(`${API_V1}${path}`, {
      ...init,
      cache: 'no-store',
      headers: { ...init.headers, Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    });
  } catch {
    return { ok: false, status: 0 };
  }
  if (!res.ok) return { ok: false, status: res.status, body: await res.json().catch(() => undefined) };
  if (res.status === 204) return { ok: true, data: undefined as T }; // no content (e.g. DELETE)
  return { ok: true, data: (await res.json()) as T };
}
