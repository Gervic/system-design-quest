import type { MentorMessageOut } from './types';

export type MentorError = 'unauthorized' | 'not_found' | 'rate_limited' | 'session_full' | 'invalid' | 'unavailable';
export type MentorResult = { ok: true; data: MentorMessageOut } | { ok: false; code: MentorError };

const KNOWN: MentorError[] = ['unauthorized', 'not_found', 'rate_limited', 'session_full', 'invalid', 'unavailable'];

export async function sendMentorMessage(input: {
  message: string;
  session_id?: string;
  mission_id?: string | null;
  architecture_id?: string | null;
  /** The language the page is shown in; the mentor answers in it. */
  language?: 'en' | 'pt-BR';
}): Promise<MentorResult> {
  const body: Record<string, string> = { message: input.message };
  if (input.session_id) body.session_id = input.session_id;
  if (input.mission_id) body.mission_id = input.mission_id;
  if (input.architecture_id) body.architecture_id = input.architecture_id;
  if (input.language) body.language = input.language;
  let res: Response;
  try {
    res = await fetch('/api/mentor/messages', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  } catch {
    return { ok: false, code: 'unavailable' };
  }
  const data: unknown = await res.json().catch(() => null);
  if (res.ok) return { ok: true, data: data as MentorMessageOut };
  const code = (data as { code?: string } | null)?.code as MentorError | undefined;
  return { ok: false, code: code && KNOWN.includes(code) ? code : 'unavailable' };
}

export async function deleteMentorSession(id: string): Promise<boolean> {
  try {
    const res = await fetch(`/api/mentor/sessions/${encodeURIComponent(id)}`, { method: 'DELETE' });
    return res.ok;
  } catch {
    return false;
  }
}
