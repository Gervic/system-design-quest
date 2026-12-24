import { NextResponse } from 'next/server';
import { authedFetch } from '@/lib/api/authed';

export async function POST(req: Request) {
  const body = (await req.json().catch(() => null)) as { architecture?: unknown; mission_id?: unknown } | null;
  if (typeof body !== 'object' || body === null || typeof body.architecture !== 'object') {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  const payload = {
    architecture: body.architecture,
    ...(typeof body.mission_id === 'string' ? { mission_id: body.mission_id } : {}),
  };
  const result = await authedFetch<unknown>('/architectures/validate', { method: 'POST', body: JSON.stringify(payload) });
  if (result.ok) return NextResponse.json(result.data);
  const status = result.status === 401 ? 401 : result.status === 422 ? 422 : 503;
  return NextResponse.json({ code: status === 401 ? 'unauthorized' : status === 422 ? 'invalid' : 'unavailable' }, { status });
}
