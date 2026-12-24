import { NextResponse } from 'next/server';
import { backendLogin, backendRegister, clientAddress } from '@/lib/auth/server';
import { setSessionCookie } from '@/lib/auth/session';

const STATUS = { username_taken: 409, validation: 422, rate_limited: 429, unavailable: 503 } as const;

export async function POST(request: Request) {
  const body: unknown = await request.json().catch(() => null);
  if (typeof body !== 'object' || body === null || Array.isArray(body)) {
    return NextResponse.json({ code: 'validation' }, { status: 422 });
  }
  const payload = body as Record<string, unknown>;
  const registered = await backendRegister(payload, clientAddress(request));
  if (!registered.ok) {
    const status = STATUS[registered.code as keyof typeof STATUS] ?? 400;
    return NextResponse.json({ code: registered.code }, { status });
  }
  // The backend answers the same whether the account is new or the e-mail already existed. Sign in right away:
  // that only works for the real owner, so a failure here never says whether the address is registered.
  const login = await backendLogin(String(payload.email), String(payload.password), clientAddress(request));
  if (!login.ok) {
    if (login.code === 'invalid_credentials') return NextResponse.json({ code: 'sign_in_instead' }, { status: 401 });
    const status = STATUS[login.code as keyof typeof STATUS] ?? 503;
    return NextResponse.json({ code: login.code }, { status });
  }
  setSessionCookie(login.data.access_token);
  return NextResponse.json({ ok: true }, { status: 201 });
}
