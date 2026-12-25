import 'server-only';
import { unwrap } from './unwrap';
import type { LessonOut, ProgressOut, QuizOut, TrackOut } from './types';
import { authedFetch } from './authed';

// Lesson content follows the language the learner is browsing in (the page locale), not only the profile preference:
// the backend reads it from Accept-Language and falls back to English when a lesson has no translation yet.
const inLocale = (locale: string): RequestInit => ({ headers: { 'Accept-Language': locale } });

export const getTracks = async (locale: string) => unwrap(await authedFetch<TrackOut[]>('/tracks', inLocale(locale)), locale);
export const getLesson = async (id: string, locale: string) =>
  unwrap(await authedFetch<LessonOut>(`/lessons/${encodeURIComponent(id)}`, inLocale(locale)), locale);
export const getQuiz = async (id: string, locale: string) =>
  unwrap(await authedFetch<QuizOut>(`/quizzes/${encodeURIComponent(id)}`, inLocale(locale)), locale);
export const getProgress = async (locale: string) =>
  unwrap(await authedFetch<ProgressOut>('/profile/progress'), locale);
