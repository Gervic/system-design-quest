import { NextResponse } from 'next/server';
import { ID_RE, proxyAdmin } from '@/lib/api/admin-proxy';

export async function PUT(req: Request, { params }: { params: { id: string } }) {
  if (!ID_RE.test(params.id)) return NextResponse.json({ code: 'not_found' }, { status: 404 });
  const body = (await req.json().catch(() => null)) as { content?: unknown } | null;
  if (typeof body !== 'object' || body === null || typeof body.content !== 'object' || body.content === null) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  return proxyAdmin('PUT', `/admin/content/drafts/${params.id}`, { content: body.content });
}
