import createMiddleware from 'next-intl/middleware';
import { NextResponse, type NextRequest } from 'next/server';
import { routing } from './i18n/routing';
import { SESSION_COOKIE, sessionCookieOptions } from './lib/auth/cookie';
import { needsRefresh, requestRefresh } from './lib/auth/refresh';

const intl = createMiddleware(routing);
const API_V1 = `${(process.env.API_URL ?? process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000').replace(/\/$/, '')}/api/v1`;

export default async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const isApi = pathname.startsWith('/api/');
  // API routes get no locale handling; the auth handlers set or clear the cookie themselves.
  const response = isApi ? NextResponse.next() : intl(request);
  if (pathname.startsWith('/api/auth/')) return response;

  // Keep an active session alive: renew the token shortly before it expires.
  const token = request.cookies.get(SESSION_COOKIE)?.value;
  if (token && needsRefresh(token, Math.floor(Date.now() / 1000))) {
    const outcome = await requestRefresh(token, API_V1);
    if (outcome.status === 'renewed') response.cookies.set(SESSION_COOKIE, outcome.token, sessionCookieOptions());
    else if (outcome.status === 'rejected') response.cookies.delete(SESSION_COOKIE);
  }
  return response;
}

export const config = {
  // Skip Next internals and static files. API routes are included only to renew the session during long
  // interactions (for example a builder session that never navigates).
  matcher: ['/((?!_next|.*\\..*).*)'],
};
