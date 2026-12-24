import 'server-only';
import { cookies } from 'next/headers';
import { SESSION_COOKIE, sessionCookieOptions } from './cookie';

export { SESSION_COOKIE };

export function setSessionCookie(token: string) {
  cookies().set(SESSION_COOKIE, token, sessionCookieOptions());
}

export function clearSessionCookie() {
  cookies().delete(SESSION_COOKIE);
}

export function getSessionToken(): string | undefined {
  return cookies().get(SESSION_COOKIE)?.value;
}
