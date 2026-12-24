import type { Draft, GeneratedLesson, GenerationInput, PublishInput } from './types';

export type AdminError =
  | 'unauthorized' | 'forbidden' | 'not_found' | 'rate_limited' | 'invalid' | 'unavailable' | 'conflict'
  | 'not_editable' | 'has_errors' | 'not_reviewable' | 'not_approved' | 'module_not_found'
  | 'slug_in_other_module' | 'language_exists' | 'slug_taken' | 'invalid_content';
export type AdminResult<T> = { ok: true; data: T } | { ok: false; code: AdminError };

const KNOWN = new Set<string>([
  'unauthorized', 'forbidden', 'not_found', 'rate_limited', 'invalid', 'unavailable', 'conflict', 'not_editable', 'has_errors',
  'not_reviewable', 'not_approved', 'module_not_found', 'slug_in_other_module', 'language_exists', 'slug_taken', 'invalid_content',
]);

async function call<T>(method: string, url: string, body?: unknown): Promise<AdminResult<T>> {
  let res: Response;
  try {
    res = await fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body === undefined ? undefined : JSON.stringify(body) });
  } catch {
    return { ok: false, code: 'unavailable' };
  }
  const data: unknown = await res.json().catch(() => null);
  if (res.ok) return { ok: true, data: data as T };
  const code = (data as { code?: string } | null)?.code;
  return { ok: false, code: code && KNOWN.has(code) ? (code as AdminError) : 'unavailable' };
}

const base = '/api/admin/content';
const id = (v: string) => encodeURIComponent(v);

export const generateDraft = (input: GenerationInput) => call<Draft>('POST', `${base}/generate`, input);
export const saveDraft = (draftId: string, content: GeneratedLesson) => call<Draft>('PUT', `${base}/drafts/${id(draftId)}`, { content });
export const approveDraft = (draftId: string) => call<Draft>('POST', `${base}/drafts/${id(draftId)}/approve`);
export const rejectDraft = (draftId: string) => call<Draft>('POST', `${base}/drafts/${id(draftId)}/reject`);
export const publishDraft = (draftId: string, input: PublishInput) =>
  call<{ status: 'published'; lesson_id: string }>('POST', `${base}/drafts/${id(draftId)}/publish`, input);
