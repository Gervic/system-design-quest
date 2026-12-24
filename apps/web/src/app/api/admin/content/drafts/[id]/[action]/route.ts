import { NextResponse } from 'next/server';
import { ID_RE, proxyAdmin } from '@/lib/api/admin-proxy';

const ACTIONS = new Set(['approve', 'reject', 'publish']);

export async function POST(req: Request, { params }: { params: { id: string; action: string } }) {
  if (!ID_RE.test(params.id) || !ACTIONS.has(params.action)) return NextResponse.json({ code: 'not_found' }, { status: 404 });
  const path = `/admin/content/drafts/${params.id}/${params.action}`;
  if (params.action !== 'publish') return proxyAdmin('POST', path);
  const body = (await req.json().catch(() => null)) as Record<string, unknown> | null;
  if (typeof body !== 'object' || body === null || Array.isArray(body)) return NextResponse.json({ code: 'invalid' }, { status: 422 });
  const { module_slug, lesson_slug, order } = body;
  return proxyAdmin('POST', path, { module_slug, lesson_slug, ...(order === undefined ? {} : { order }) });
}
