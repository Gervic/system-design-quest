import { NextResponse } from 'next/server';
import { backendLogin, clientAddress } from '@/lib/auth/server';
import { setSessionCookie } from '@/lib/auth/session';

export async function POST(request: Request) {
  const body: unknown = await request.json().catch(() => null);
  const { email, password } = (body ?? {}) as { email?: unknown; password?: unknown };
  if (typeof email !== 'string' || typeof password !== 'string') {
    return NextResponse.json({ code: 'validation' }, { status: 422 });
  }
  const result = await backendLogin(email, password, clientAddress(request));
  if (!result.ok) {
    return NextResponse.json({ code: result.code }, { status: result.code === 'unavailable' ? 503 : result.code === 'rate_limited' ? 429 : 401 });
  }
  setSessionCookie(result.data.access_token);
  return NextResponse.json({ ok: true });
}
