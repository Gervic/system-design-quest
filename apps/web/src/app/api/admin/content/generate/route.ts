import { NextResponse } from 'next/server';
import { proxyAdmin } from '@/lib/api/admin-proxy';

export async function POST(req: Request) {
  const body = (await req.json().catch(() => null)) as Record<string, unknown> | null;
  if (typeof body !== 'object' || body === null || Array.isArray(body)) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  // Forward only the fields an editor may set; the backend validates them strictly.
  const { topic, level, language, learning_objectives, content_types, approved_sources } = body;
  return proxyAdmin('POST', '/admin/content/generate', { topic, level, language, learning_objectives, content_types, approved_sources }, 201);
}
