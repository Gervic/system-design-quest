import { needsRefresh, REFRESH_WITHIN_SECONDS, requestRefresh, tokenExpiry } from '@/lib/auth/refresh';

const b64url = (value: object) => btoa(JSON.stringify(value)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const jwt = (payload: object) => `${b64url({ alg: 'HS256', typ: 'JWT' })}.${b64url(payload)}.signature`;

const NOW = 1_800_000_000;

describe('tokenExpiry', () => {
  it('reads exp from the payload', () => expect(tokenExpiry(jwt({ sub: 'u', exp: NOW + 60 }))).toBe(NOW + 60));

  it.each(['', 'garbage', 'a.b', 'a.%%%.c', `a.${b64url({ sub: 'u' })}.c`, `a.${b64url({ exp: 'soon' })}.c`])(
    'returns null for %j',
    (token) => expect(tokenExpiry(token)).toBeNull(),
  );

  it('handles payloads that need base64 padding', () => {
    for (const extra of ['', 'x', 'xy', 'xyz']) {
      expect(tokenExpiry(jwt({ sub: `user${extra}`, exp: NOW }))).toBe(NOW);
    }
  });
});

describe('needsRefresh', () => {
  it('is false for a fresh token', () => expect(needsRefresh(jwt({ exp: NOW + 29 * 60 }), NOW)).toBe(false));
  it('is true inside the renewal window', () => {
    expect(needsRefresh(jwt({ exp: NOW + REFRESH_WITHIN_SECONDS }), NOW)).toBe(true);
    expect(needsRefresh(jwt({ exp: NOW + 5 }), NOW)).toBe(true);
  });
  it('is false once expired (the user must sign in again) or unreadable', () => {
    expect(needsRefresh(jwt({ exp: NOW }), NOW)).toBe(false);
    expect(needsRefresh(jwt({ exp: NOW - 10 }), NOW)).toBe(false);
    expect(needsRefresh('garbage', NOW)).toBe(false);
  });
});

describe('requestRefresh', () => {
  const reply = (status: number, body?: unknown) => vi.fn().mockResolvedValue(new Response(body === undefined ? null : JSON.stringify(body), { status }));

  it('sends the token as a bearer credential and returns the renewed one', async () => {
    const fetchMock = reply(200, { access_token: 'new.token.value', token_type: 'bearer' });
    expect(await requestRefresh('old.token.value', 'http://api/api/v1', fetchMock)).toEqual({ status: 'renewed', token: 'new.token.value' });
    const [url, init] = fetchMock.mock.calls[0] as [string, RequestInit];
    expect(url).toBe('http://api/api/v1/auth/refresh');
    expect(init.method).toBe('POST');
    expect((init.headers as Record<string, string>).Authorization).toBe('Bearer old.token.value');
  });

  it('treats a 401 as a definitive refusal', async () => {
    expect(await requestRefresh('t', 'http://api', reply(401, { detail: { code: 'session_expired' } }))).toEqual({ status: 'rejected' });
  });

  it.each([
    ['a rate limit', reply(429, { detail: { code: 'rate_limited' } })],
    ['a server error', reply(500)],
    ['a malformed answer', reply(200, { nope: true })],
    ['an unreachable backend', vi.fn().mockRejectedValue(new Error('down'))],
  ])('keeps the current session on %s', async (_name, fetchMock) => {
    expect(await requestRefresh('t', 'http://api', fetchMock)).toEqual({ status: 'unavailable' });
  });
});
