import type { components } from '../api/schema.generated';

type S = components['schemas'];

export type MentorReply = S['ReplyOut'];
export type ReplyKind = MentorReply['kind'];
export type MentorMessageOut = S['MessageOut'];
