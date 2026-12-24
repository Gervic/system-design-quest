/**
 * API types. They are derived from the generated OpenAPI types (`schema.generated.ts`, which comes from the backend's
 * Pydantic models), so a change to a response model shows up here as a type error instead of a runtime surprise.
 * Do not redefine response shapes by hand; add an alias here (and fix the backend model if it is too loose).
 */
import type { components } from './schema.generated';

type S = components['schemas'];

export type Profile = S['ProfileResponse'];
export type Me = S['MeResponse'];

export type LessonStatus = S['LessonOut']['status'];
export type LessonSummary = S['LessonSummary'];
export type ModuleOut = S['ModuleOut'];
export type TrackOut = S['TrackOut'];

export type LessonOut = S['LessonOut'];
export type ContentBlock = LessonOut['content']['blocks'][number];

export type QuestionOut = S['app__modules__learning__schemas__QuizOut']['questions'][number];
export type QuizOut = S['app__modules__learning__schemas__QuizOut'];

export type QuestionResult = S['QuestionResult'];
export type AttemptOut = S['AttemptOut'];
export type LessonCompleteOut = S['LessonCompleteOut'];

export type ProgressOut = S['ProgressOut'];

export type MissionStatus = S['MissionOut']['status'];
export type RequirementOut = S['RequirementOut'];
export type MissionOut = S['MissionOut'];
export type MissionCompleteOut = S['MissionCompleteOut'];

export type AchievementOut = S['AchievementOut'];
export type XPEventOut = S['XPEventOut'];
