import type { Run } from './types';

export type SimulationError = 'unauthorized' | 'not_found' | 'cycle' | 'invalid' | 'unavailable';
export type SimulationCallResult = { ok: true; run: Run } | { ok: false; code: SimulationError };

export async function runSimulation(input: {
  architecture_id: string;
  scenario_slug: string;
  requests_per_second?: number;
}): Promise<SimulationCallResult> {
  let res: Response;
  try {
    res = await fetch('/api/simulations/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(input),
    });
  } catch {
    return { ok: false, code: 'unavailable' };
  }
  const data: unknown = await res.json().catch(() => null);
  if (res.ok) return { ok: true, run: data as Run };
  if (res.status === 401) return { ok: false, code: 'unauthorized' };
  if (res.status === 404) return { ok: false, code: 'not_found' };
  if (res.status === 422) {
    const code = (data as { code?: string } | null)?.code;
    return { ok: false, code: code === 'cycle_not_supported' ? 'cycle' : 'invalid' };
  }
  return { ok: false, code: 'unavailable' };
}

export async function fetchRun(id: string): Promise<SimulationCallResult> {
  let res: Response;
  try {
    res = await fetch(`/api/simulations/${encodeURIComponent(id)}`);
  } catch {
    return { ok: false, code: 'unavailable' };
  }
  const data: unknown = await res.json().catch(() => null);
  if (res.ok) return { ok: true, run: data as Run };
  return { ok: false, code: res.status === 401 ? 'unauthorized' : res.status === 404 ? 'not_found' : 'unavailable' };
}
