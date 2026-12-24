import { NextResponse } from 'next/server';
import { authedFetch } from '@/lib/api/authed';

export async function POST() {
  const result = await authedFetch<unknown>('/auth/resend-verification', { method: 'POST' });
  if (result.ok) return NextResponse.json({ ok: true }, { status: 202 });
  if (result.status === 401) return NextResponse.json({ code: 'unauthorized' }, { status: 401 });
  if (result.status === 429) return NextResponse.json({ code: 'rate_limited' }, { status: 429 });
  return NextResponse.json({ code: 'unavailable' }, { status: 503 });
}
