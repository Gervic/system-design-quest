import { NextResponse } from 'next/server';
import { proxyRequest } from '@/lib/api/proxy';

export async function POST(req: Request) {
  const body = (await req.json().catch(() => null)) as Record<string, unknown> | null;
  if (typeof body !== 'object' || body === null || Array.isArray(body)) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  // Forward only the fields the client may set.
  const { title, mission_id, architecture } = body;
  return proxyRequest('POST', '/architectures', { title, mission_id, architecture });
}
