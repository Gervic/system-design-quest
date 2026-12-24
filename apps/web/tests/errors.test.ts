import { mapBackendError } from '@/lib/auth/errors';

describe('mapBackendError', () => {
  it.each([
    [401, 'Incorrect email or password', 'invalid_credentials'],
    [409, 'Username already taken', 'username_taken'],
    [409, 'Email already registered', 'unknown'],
    [409, undefined, 'unknown'],
    [400, { code: 'invalid_token' }, 'invalid_token'],
    [400, undefined, 'unknown'],
    [429, { code: 'rate_limited' }, 'rate_limited'],
    [422, [{ msg: 'x' }], 'validation'],
    [500, undefined, 'unavailable'],
    [404, undefined, 'unknown'],
  ])('status %s / %j -> %s', (status, detail, expected) => {
    expect(mapBackendError(status as number, detail)).toBe(expected);
  });
});
