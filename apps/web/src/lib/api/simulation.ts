import 'server-only';
import { authedFetch } from './authed';
import type { Run, RunSummary, Scenario } from '@/lib/simulation/types';
import { unwrap } from './unwrap';

export const getScenarios = async (locale: string) => unwrap(await authedFetch<Scenario[]>('/scenarios'), locale);
export const listRuns = async (architectureId: string, locale: string) =>
  unwrap(await authedFetch<RunSummary[]>(`/simulations?architecture_id=${encodeURIComponent(architectureId)}&limit=50`), locale);
export const getRun = async (id: string, locale: string) =>
  unwrap(await authedFetch<Run>(`/simulations/${encodeURIComponent(id)}`), locale);
