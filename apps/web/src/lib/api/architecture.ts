import 'server-only';
import { authedFetch } from './authed';
import type { CatalogComponent, Project, ProjectDetail } from '@/lib/builder/types';
import { unwrap } from './unwrap';

export const getComponents = async (locale: string) =>
  unwrap(await authedFetch<CatalogComponent[]>('/components'), locale);
export const listProjects = async (locale: string) =>
  unwrap(await authedFetch<Project[]>('/architectures?limit=50'), locale);
export const getProject = async (id: string, locale: string) =>
  unwrap(await authedFetch<ProjectDetail>(`/architectures/${encodeURIComponent(id)}`), locale);
