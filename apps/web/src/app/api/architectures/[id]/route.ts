import { NextResponse } from 'next/server';
import { proxyRequest } from '@/lib/api/proxy';

const ID_RE = /^[A-Za-z0-9-]{1,64}$/;

export async function PUT(req: Request, { params }: { params: { id: string } }) {
  if (!ID_RE.test(params.id)) return NextResponse.json({ code: 'not_found' }, { status: 404 });
  const body = (await req.json().catch(() => null)) as { architecture?: unknown } | null;
  if (typeof body !== 'object' || body === null || typeof body.architecture !== 'object') {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  return proxyRequest('PUT', `/architectures/${params.id}`, { architecture: body.architecture });
}
