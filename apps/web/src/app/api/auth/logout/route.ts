import { NextResponse } from 'next/server';
import { backendLogout } from '@/lib/auth/server';
import { clearSessionCookie, getSessionToken } from '@/lib/auth/session';

export async function POST() {
  const token = getSessionToken();
  // Revoke on the backend first so a copied token stops working; the cookie is cleared even if that call fails.
  if (token) await backendLogout(token);
  clearSessionCookie();
  return NextResponse.json({ ok: true });
}
