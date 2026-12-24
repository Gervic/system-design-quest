import 'server-only';
import { NextResponse } from 'next/server';
import type { BackendResult } from './server';

const STATUS = { invalid_token: 400, validation: 422, rate_limited: 429, unavailable: 503 } as const;

/** Reads a JSON object body, or null when it is not one. */
export async function readObject(request: Request): Promise<Record<string, unknown> | null> {
  const body: unknown = await request.json().catch(() => null);
  return typeof body === 'object' && body !== null && !Array.isArray(body) ? (body as Record<string, unknown>) : null;
}

/** Maps a backend result to the stable `{ ok }` / `{ code }` answer used by the auth handlers. */
export function answer(result: BackendResult<unknown>, okStatus = 200) {
  if (result.ok) return NextResponse.json({ ok: true }, { status: okStatus });
  const status = STATUS[result.code as keyof typeof STATUS] ?? 400;
  return NextResponse.json({ code: result.code }, { status });
}

export const invalidBody = () => NextResponse.json({ code: 'validation' }, { status: 422 });
