import 'server-only';
import { authedFetch } from './authed';
import type { AchievementOut, MissionOut, XPEventOut } from './types';
import { unwrap } from './unwrap';

export const getMissions = async (locale: string) => unwrap(await authedFetch<MissionOut[]>('/missions'), locale);
export const getMission = async (id: string, locale: string) =>
  unwrap(await authedFetch<MissionOut>(`/missions/${encodeURIComponent(id)}`), locale);
export const getAchievements = async (locale: string) =>
  unwrap(await authedFetch<AchievementOut[]>('/profile/achievements'), locale);
export const getXpHistory = async (locale: string, limit = 10) =>
  unwrap(await authedFetch<XPEventOut[]>(`/profile/xp-history?limit=${limit}`), locale);
