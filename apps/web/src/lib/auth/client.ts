import type { AuthErrorCode } from './errors';

export type AuthResult = { ok: true } | { ok: false; code: AuthErrorCode };

const CODES: readonly AuthErrorCode[] = [
  'invalid_credentials',
  'sign_in_instead',
  'invalid_token',
  'username_taken',
  'validation',
  'rate_limited',
  'unavailable',
  'unknown',
];

async function post(url: string, payload?: unknown): Promise<AuthResult> {
  let res: Response;
  try {
    res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: payload === undefined ? undefined : JSON.stringify(payload),
    });
  } catch {
    return { ok: false, code: 'unavailable' };
  }
  if (res.ok) return { ok: true };
  const data: unknown = await res.json().catch(() => null);
  const code = typeof data === 'object' && data !== null ? (data as { code?: unknown }).code : undefined;
  // The response is untrusted: only accept known codes.
  return { ok: false, code: CODES.find((c) => c === code) ?? 'unknown' };
}

export const login = (email: string, password: string) => post('/api/auth/login', { email, password });

export type RegisterInput = {
  email: string;
  password: string;
  username: string;
  display_name?: string;
  language: 'en' | 'pt-BR';
  initial_knowledge_level: 'beginner' | 'intermediate' | 'advanced';
};

export const register = (input: RegisterInput) => post('/api/auth/register', input);
export const logout = () => post('/api/auth/logout');

export const forgotPassword = (email: string) => post('/api/auth/forgot-password', { email });
export const resetPassword = (token: string, newPassword: string) =>
  post('/api/auth/reset-password', { token, new_password: newPassword });
export const verifyEmail = (token: string) => post('/api/auth/verify-email', { token });
export const resendVerification = () => post('/api/auth/resend-verification');
