import 'server-only';
import { NextResponse } from 'next/server';
import { authedFetch } from './authed';

const ID_RE = /^[A-Za-z0-9-]{1,64}$/;

export type ProxyCode = 'unauthorized' | 'not_found' | 'invalid' | 'not_available' | 'unavailable';

/** Forwards a POST to the backend for the signed-in user and maps failures to stable codes. */
export async function proxyPost(id: string, path: (id: string) => string, body?: unknown) {
  if (!ID_RE.test(id)) return NextResponse.json({ code: 'not_found' satisfies ProxyCode }, { status: 404 });
  const result = await authedFetch<unknown>(path(id), {
    method: 'POST',
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (result.ok) return NextResponse.json(result.data);
  const map: Record<number, [ProxyCode, number]> = {
    401: ['unauthorized', 401],
    404: ['not_found', 404],
    409: ['not_available', 409],
    422: ['invalid', 422],
  };
  const [code, status] = map[result.status] ?? ['unavailable', 503];
  return NextResponse.json({ code }, { status });
}

/** Forwards an arbitrary JSON request. Validation failures keep their `issues` (they are safe, structured guidance). */
export async function proxyRequest(method: 'POST' | 'PUT', path: string, body: unknown) {
  const result = await authedFetch<unknown>(path, { method, body: JSON.stringify(body) });
  if (result.ok) return NextResponse.json(result.data, { status: method === 'POST' ? 201 : 200 });
  if (result.status === 422) {
    const detail = (result.body as { detail?: { issues?: unknown } } | undefined)?.detail;
    return NextResponse.json({ code: 'invalid', issues: Array.isArray(detail?.issues) ? detail.issues : undefined }, { status: 422 });
  }
  const map: Record<number, [ProxyCode | 'limit_reached', number]> = {
    401: ['unauthorized', 401],
    404: ['not_found', 404],
    409: ['limit_reached', 409],
  };
  const [code, status] = map[result.status] ?? ['unavailable', 503];
  return NextResponse.json({ code }, { status });
}
