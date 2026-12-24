export type AuthErrorCode =
  | 'invalid_credentials'
  | 'sign_in_instead'
  | 'invalid_token'
  | 'username_taken'
  | 'validation'
  | 'rate_limited'
  | 'unavailable'
  | 'unknown';

/** Maps a backend response to a stable, localizable error code. */
export function mapBackendError(status: number, detail: unknown): AuthErrorCode {
  if (status === 401) return 'invalid_credentials';
  if (status === 400) return (detail as { code?: unknown } | undefined)?.code === 'invalid_token' ? 'invalid_token' : 'unknown';
  if (status === 409) {
    // The backend only answers 409 for a taken username; an existing e-mail is deliberately not reported.
    const text = typeof detail === 'string' ? detail.toLowerCase() : '';
    return text.includes('username') ? 'username_taken' : 'unknown';
  }
  if (status === 429) return 'rate_limited';
  if (status === 422) return 'validation';
  if (status >= 500) return 'unavailable';
  return 'unknown';
}
