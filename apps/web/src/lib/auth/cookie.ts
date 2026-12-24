/** The session cookie's name and settings. Edge-safe (no `server-only`, no `next/headers`): the middleware uses it too. */
export const SESSION_COOKIE = 'sdq_token';
// Matches the backend's ACCESS_TOKEN_EXPIRE_MINUTES default (30): the cookie lives as long as the token.
export const SESSION_MAX_AGE_SECONDS = 30 * 60;

export function sessionCookieOptions() {
  return {
    httpOnly: true,
    sameSite: 'lax' as const,
    secure: process.env.NODE_ENV === 'production',
    path: '/',
    maxAge: SESSION_MAX_AGE_SECONDS,
  };
}
