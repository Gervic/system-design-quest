import 'server-only';
import { authedFetch } from './authed';
import type { Draft, DraftSummary } from '@/lib/admin/types';
import { unwrap } from './unwrap';

const STATUS_RE = /^(ready_for_review|invalid|failed|approved|rejected|published)$/;

export const listDrafts = async (locale: string, status?: string) =>
  unwrap(await authedFetch<DraftSummary[]>(`/admin/content/drafts?limit=50${status && STATUS_RE.test(status) ? `&status=${status}` : ''}`), locale);
export const getDraft = async (id: string, locale: string) =>
  unwrap(await authedFetch<Draft>(`/admin/content/drafts/${encodeURIComponent(id)}`), locale);
