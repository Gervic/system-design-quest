import 'server-only';
import { unwrap } from './unwrap';
import type { LessonOut, ProgressOut, QuizOut, TrackOut } from './types';
import { authedFetch } from './authed';

export const getTracks = async (locale: string) => unwrap(await authedFetch<TrackOut[]>('/tracks'), locale);
export const getLesson = async (id: string, locale: string) =>
  unwrap(await authedFetch<LessonOut>(`/lessons/${encodeURIComponent(id)}`), locale);
export const getQuiz = async (id: string, locale: string) =>
  unwrap(await authedFetch<QuizOut>(`/quizzes/${encodeURIComponent(id)}`), locale);
export const getProgress = async (locale: string) =>
  unwrap(await authedFetch<ProgressOut>('/profile/progress'), locale);
