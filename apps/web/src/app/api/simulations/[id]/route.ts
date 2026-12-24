import { NextResponse } from 'next/server';
import { authedFetch } from '@/lib/api/authed';

const ID_RE = /^[A-Za-z0-9-]{1,64}$/;

export async function GET(_req: Request, { params }: { params: { id: string } }) {
  if (!ID_RE.test(params.id)) return NextResponse.json({ code: 'not_found' }, { status: 404 });
  const result = await authedFetch<unknown>(`/simulations/${params.id}`);
  if (result.ok) return NextResponse.json(result.data);
  const status = result.status === 401 ? 401 : result.status === 404 ? 404 : 503;
  const code = status === 401 ? 'unauthorized' : status === 404 ? 'not_found' : 'unavailable';
  return NextResponse.json({ code }, { status });
}
