import 'server-only';
import { NextResponse } from 'next/server';
import { authedFetch } from './authed';

export const ID_RE = /^[A-Za-z0-9-]{1,36}$/;
const WORKFLOW_CODES = new Set([
  'not_editable', 'has_errors', 'not_reviewable', 'not_approved', 'module_not_found', 'slug_in_other_module',
  'language_exists', 'slug_taken', 'invalid_content',
]);

/** Forwards an admin request. Only stable codes ever reach the browser, never backend text. */
export async function proxyAdmin(method: 'POST' | 'PUT', path: string, body?: unknown, okStatus = 200) {
  const result = await authedFetch<unknown>(path, { method, body: body === undefined ? undefined : JSON.stringify(body) });
  if (result.ok) return NextResponse.json(result.data, { status: okStatus });
  const detail = (result.body as { detail?: { code?: unknown } } | undefined)?.detail;
  const domain = typeof detail === 'object' && detail !== null && typeof detail.code === 'string' ? detail.code : undefined;
  switch (result.status) {
    case 401: return NextResponse.json({ code: 'unauthorized' }, { status: 401 });
    case 403: return NextResponse.json({ code: 'forbidden' }, { status: 403 });
    case 404: return NextResponse.json({ code: 'not_found' }, { status: 404 });
    case 409: return NextResponse.json({ code: domain && WORKFLOW_CODES.has(domain) ? domain : 'conflict' }, { status: 409 });
    case 422: return NextResponse.json({ code: 'invalid' }, { status: 422 });
    case 429: return NextResponse.json({ code: 'rate_limited' }, { status: 429 });
    default: return NextResponse.json({ code: 'unavailable' }, { status: 503 });
  }
}
