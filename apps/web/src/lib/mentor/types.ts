export type ReplyKind = 'socratic' | 'hint' | 'boundary' | 'fallback';

export type MentorReply = {
  kind: ReplyKind;
  text: string;
  questions: string[];
  hint_level: number;
  focus: string;
  /** Deterministic facts the reply is grounded on (codes), kept apart from the suggestion text. */
  grounded_on: string[];
  source: 'rule_based' | 'llm';
  is_evaluation: false;
};

export type MentorMessageOut = { session_id: string; reply: MentorReply };
