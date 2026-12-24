import type { components } from '../api/schema.generated';

type S = components['schemas'];

export type Draft = S['DraftOut'];
export type DraftSummary = S['DraftSummary'];
export type DraftStatus = Draft['status'];
export type GeneratedLesson = S['GeneratedLesson-Output'];
export type Block = GeneratedLesson['blocks'][number];
export type QuizQuestion = GeneratedLesson['quiz']['questions'][number];
export type Issue = S['Issue'];
export type ApprovedSource = S['ApprovedSource'];
// The API fills in the defaults of `content_types` and `approved_sources`; the form always sends both.
export type GenerationInput = Required<S['GenerationInput']>;
export type ContentType = GenerationInput['content_types'][number];
export type PublishInput = S['PublishRequest'];
