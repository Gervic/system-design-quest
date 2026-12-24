/**
 * Session renewal, used by the middleware (so it must stay edge-safe: no Node APIs, no `server-only`).
 *
 * The access token lives 30 minutes. While the user is active the middleware renews it shortly before it expires by
 * calling the backend's POST /auth/refresh, and stores the new token in the cookie. The backend decides everything:
 * it renews only a valid token, never past the absolute session limit, and never a revoked one. The expiry read here
 * comes from an unverified payload and only decides *when to ask*.
 */

/** Renew when less than this is left (half the token lifetime). */
export const REFRESH_WITHIN_SECONDS = 15 * 60;

/** `exp` (epoch seconds) from the token payload, or null when it is not a readable JWT. Not verified. */
export function tokenExpiry(token: string): number | null {
  const payload = token.split('.')[1];
  if (!payload) return null;
  try {
    const json = atob(payload.replace(/-/g, '+').replace(/_/g, '/').padEnd(Math.ceil(payload.length / 4) * 4, '='));
    const exp = (JSON.parse(json) as { exp?: unknown }).exp;
    return typeof exp === 'number' && Number.isFinite(exp) ? exp : null;
  } catch {
    return null;
  }
}

/** True for a token that has not expired yet but is inside the renewal window. */
export function needsRefresh(token: string, nowSeconds: number): boolean {
  const exp = tokenExpiry(token);
  return exp !== null && exp > nowSeconds && exp - nowSeconds <= REFRESH_WITHIN_SECONDS;
}

export type RefreshOutcome =
  | { status: 'renewed'; token: string }
  | { status: 'rejected' } // the backend refuses this session for good (revoked, past its limit): sign in again
  | { status: 'unavailable' }; // temporary: keep the current token and try again on a later request

export async function requestRefresh(
  token: string,
  apiV1: string,
  fetchImpl: typeof fetch = fetch,
): Promise<RefreshOutcome> {
  try {
    const res = await fetchImpl(`${apiV1}/auth/refresh`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${token}` },
      cache: 'no-store',
    });
    if (res.status === 401) return { status: 'rejected' };
    if (!res.ok) return { status: 'unavailable' };
    const body: unknown = await res.json().catch(() => null);
    const renewed = typeof body === 'object' && body !== null ? (body as { access_token?: unknown }).access_token : undefined;
    return typeof renewed === 'string' && renewed ? { status: 'renewed', token: renewed } : { status: 'unavailable' };
  } catch {
    return { status: 'unavailable' };
  }
}
