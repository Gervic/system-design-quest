import { NextResponse } from 'next/server';
import { authedFetch } from '@/lib/api/authed';

const ID_RE = /^[A-Za-z0-9-]{1,64}$/;
const SLUG_RE = /^[a-z0-9-]{1,64}$/;

export async function POST(req: Request) {
  const body = (await req.json().catch(() => null)) as Record<string, unknown> | null;
  if (typeof body !== 'object' || body === null || Array.isArray(body)) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  const { architecture_id, scenario_slug, requests_per_second } = body;
  if (typeof architecture_id !== 'string' || !ID_RE.test(architecture_id) || typeof scenario_slug !== 'string' || !SLUG_RE.test(scenario_slug)) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  if (requests_per_second !== undefined && (typeof requests_per_second !== 'number' || !Number.isInteger(requests_per_second))) {
    return NextResponse.json({ code: 'invalid' }, { status: 422 });
  }
  // Forward only the fields the client may set.
  const result = await authedFetch<unknown>('/simulations/run', {
    method: 'POST',
    body: JSON.stringify({ architecture_id, scenario_slug, ...(requests_per_second === undefined ? {} : { requests_per_second }) }),
  });
  if (result.ok) return NextResponse.json(result.data, { status: 201 });
  if (result.status === 422) {
    // Only the stable code of a known domain error is passed through (never free text).
    const detail = (result.body as { detail?: { code?: unknown } } | undefined)?.detail;
    const code = detail && typeof detail === 'object' && detail.code === 'cycle_not_supported' ? 'cycle_not_supported' : 'invalid';
    return NextResponse.json({ code }, { status: 422 });
  }
  const map: Record<number, number> = { 401: 401, 404: 404 };
  const status = map[result.status] ?? 503;
  const code = status === 401 ? 'unauthorized' : status === 404 ? 'not_found' : 'unavailable';
  return NextResponse.json({ code }, { status });
}
