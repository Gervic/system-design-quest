import { NextResponse } from 'next/server';
import { proxyPost } from '@/lib/api/proxy';

export async function POST(req: Request, { params }: { params: { id: string } }) {
  const body: unknown = await req.json().catch(() => null);
  const answers = (body as { answers?: unknown } | null)?.answers;
  if (typeof answers !== 'object' || answers === null || Array.isArray(answers)) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  // Forward only the answers; never anything else the client sent.
  return proxyPost(params.id, (id) => `/quizzes/${id}/attempts`, { answers });
}
