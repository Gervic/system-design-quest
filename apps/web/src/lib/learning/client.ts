import type { AttemptOut, LessonCompleteOut, MissionCompleteOut } from '@/lib/api/types';

export type LearningResult<T> = { ok: true; data: T } | { ok: false; code: 'unauthorized' | 'invalid' | 'not_available' | 'unavailable' };

async function post<T>(url: string, payload?: unknown): Promise<LearningResult<T>> {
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
  if (res.ok) return { ok: true, data: (await res.json()) as T };
  if (res.status === 401) return { ok: false, code: 'unauthorized' };
  if (res.status === 409) return { ok: false, code: 'not_available' };
  if (res.status === 422 || res.status === 404) return { ok: false, code: 'invalid' };
  return { ok: false, code: 'unavailable' };
}

export const completeLesson = (lessonId: string) =>
  post<LessonCompleteOut>(`/api/learning/lessons/${encodeURIComponent(lessonId)}/complete`);

export const submitAttempt = (quizId: string, answers: Record<string, string>) =>
  post<AttemptOut>(`/api/learning/quizzes/${encodeURIComponent(quizId)}/attempts`, { answers });

export const completeMission = (missionId: string) =>
  post<MissionCompleteOut>(`/api/missions/${encodeURIComponent(missionId)}/complete`);
