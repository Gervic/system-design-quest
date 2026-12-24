import type { ArchitectureGraph, Issue, MissionCheck, ProjectDetail, ValidationResult } from './types';

export type BuilderError = 'unauthorized' | 'invalid' | 'limit_reached' | 'unavailable';
export type BuilderResult<T> = { ok: true; data: T } | { ok: false; code: BuilderError; issues?: Issue[] };

async function call<T>(method: string, url: string, body?: unknown): Promise<BuilderResult<T>> {
  let res: Response;
  try {
    res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    return { ok: false, code: 'unavailable' };
  }
  const data: unknown = await res.json().catch(() => null);
  if (res.ok) return { ok: true, data: data as T };
  if (res.status === 401) return { ok: false, code: 'unauthorized' };
  if (res.status === 409) return { ok: false, code: 'limit_reached' };
  if (res.status === 422) {
    const issues = (data as { issues?: Issue[] } | null)?.issues;
    return { ok: false, code: 'invalid', issues: Array.isArray(issues) ? issues : undefined };
  }
  return { ok: false, code: 'unavailable' };
}

export const createProject = (input: { title: string; mission_id?: string; architecture?: ArchitectureGraph }) =>
  call<{ id: string }>('POST', '/api/architectures', input);

export const saveProject = (id: string, architecture: ArchitectureGraph) =>
  call<ProjectDetail>('PUT', `/api/architectures/${encodeURIComponent(id)}`, { architecture });

export const validateGraph = (architecture: ArchitectureGraph, missionId: string | null) =>
  call<ValidationResult>('POST', '/api/architectures/validate', {
    architecture,
    ...(missionId ? { mission_id: missionId } : {}),
  });

export type { MissionCheck };
