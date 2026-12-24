import 'server-only';
import { cookies } from 'next/headers';

export const SESSION_COOKIE = 'sdq_token';
// Matches the backend's ACCESS_TOKEN_EXPIRE_MINUTES default (30).
const MAX_AGE_SECONDS = 30 * 60;

export function setSessionCookie(token: string) {
  cookies().set(SESSION_COOKIE, token, {
    httpOnly: true,
    sameSite: 'lax',
    secure: process.env.NODE_ENV === 'production',
    path: '/',
    maxAge: MAX_AGE_SECONDS,
  });
}

export function clearSessionCookie() {
  cookies().delete(SESSION_COOKIE);
}

export function getSessionToken(): string | undefined {
  return cookies().get(SESSION_COOKIE)?.value;
}
