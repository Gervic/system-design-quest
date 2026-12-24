import 'server-only';
import { API_V1 } from '@/lib/api/backend';
import type { Me } from '@/lib/api/types';
import { mapBackendError, type AuthErrorCode } from './errors';

export type BackendResult<T> = { ok: true; data: T } | { ok: false; code: AuthErrorCode };

async function call<T>(path: string, init: RequestInit): Promise<BackendResult<T>> {
  let res: Response;
  try {
    res = await fetch(`${API_V1}${path}`, { ...init, cache: 'no-store' });
  } catch {
    return { ok: false, code: 'unavailable' };
  }
  const body: unknown = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = typeof body === 'object' && body !== null ? (body as { detail?: unknown }).detail : undefined;
    return { ok: false, code: mapBackendError(res.status, detail) };
  }
  return { ok: true, data: body as T };
}

/** Address of the visitor as seen by this server, forwarded so the API can rate limit per visitor. */
export function clientAddress(request: Request): Record<string, string> {
  const first = request.headers.get('x-forwarded-for')?.split(',')[0]?.trim();
  return first ? { 'X-Forwarded-For': first } : {};
}

export function backendLogin(email: string, password: string, forward: Record<string, string> = {}) {
  return call<{ access_token: string }>('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...forward },
    body: JSON.stringify({ email, password }),
  });
}

export function backendRegister(payload: Record<string, unknown>, forward: Record<string, string> = {}) {
  return call<{ status: 'accepted' }>('/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...forward },
    body: JSON.stringify(payload),
  });
}

export function backendMe(token: string) {
  return call<Me>('/auth/me', { headers: { Authorization: `Bearer ${token}` } });
}

/** Revokes the user's tokens on the backend (signs out every device). Best effort: the cookie is cleared anyway. */
export function backendLogout(token: string) {
  return call<null>('/auth/logout', { method: 'POST', headers: { Authorization: `Bearer ${token}` } });
}
