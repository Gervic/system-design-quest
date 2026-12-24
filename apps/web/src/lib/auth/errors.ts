export type AuthErrorCode =
  | 'invalid_credentials'
  | 'email_taken'
  | 'username_taken'
  | 'validation'
  | 'rate_limited'
  | 'unavailable'
  | 'unknown';

/** Maps a backend response to a stable, localizable error code. */
export function mapBackendError(status: number, detail: unknown): AuthErrorCode {
  if (status === 401) return 'invalid_credentials';
  if (status === 409) {
    const text = typeof detail === 'string' ? detail.toLowerCase() : '';
    if (text.includes('username')) return 'username_taken';
    if (text.includes('email')) return 'email_taken';
    return 'unknown';
  }
  if (status === 429) return 'rate_limited';
  if (status === 422) return 'validation';
  if (status >= 500) return 'unavailable';
  return 'unknown';
}
