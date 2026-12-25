import { NextResponse } from 'next/server';
import { authedFetch } from '@/lib/api/authed';

const ID_RE = /^[A-Za-z0-9-]{1,36}$/;
const MAX_CHARS = 1000;

const optionalId = (v: unknown) => v === undefined || v === null || (typeof v === 'string' && ID_RE.test(v));

export async function POST(req: Request) {
  const body = (await req.json().catch(() => null)) as Record<string, unknown> | null;
  if (typeof body !== 'object' || body === null || Array.isArray(body)) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  const { message, session_id, mission_id, architecture_id, language } = body;
  if (
    typeof message !== 'string' || message.trim() === '' || message.length > MAX_CHARS ||
    !optionalId(session_id) || !optionalId(mission_id) || !optionalId(architecture_id) ||
    !(language === undefined || language === 'en' || language === 'pt-BR')
  ) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  // Forward only the fields the client may set; nulls are dropped.
  const payload: Record<string, string> = { message };
  if (typeof session_id === 'string') payload.session_id = session_id;
  if (typeof mission_id === 'string') payload.mission_id = mission_id;
  if (typeof architecture_id === 'string') payload.architecture_id = architecture_id;
  if (language === 'en' || language === 'pt-BR') payload.language = language;

  const result = await authedFetch<unknown>('/mentor/messages', { method: 'POST', body: JSON.stringify(payload) });
  if (result.ok) return NextResponse.json(result.data);
  // Only stable codes are passed through, never backend text.
  const detail = (result.body as { detail?: { code?: unknown } } | undefined)?.detail;
  const domainCode = typeof detail === 'object' && detail !== null ? detail.code : undefined;
  if (result.status === 429 && domainCode === 'rate_limited') return NextResponse.json({ code: 'rate_limited' }, { status: 429 });
  if (result.status === 409 && domainCode === 'session_full') return NextResponse.json({ code: 'session_full' }, { status: 409 });
  if (result.status === 401) return NextResponse.json({ code: 'unauthorized' }, { status: 401 });
  if (result.status === 404) return NextResponse.json({ code: 'not_found' }, { status: 404 });
  if (result.status === 422) return NextResponse.json({ code: 'invalid' }, { status: 422 });
  return NextResponse.json({ code: 'unavailable' }, { status: 503 });
}
