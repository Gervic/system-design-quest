export type DraftStatus = 'ready_for_review' | 'invalid' | 'failed' | 'approved' | 'rejected' | 'published';

export type Block =
  | { type: 'heading'; text: string }
  | { type: 'paragraph'; text: string }
  | { type: 'list'; items: string[] }
  | { type: 'callout'; variant: 'analogy' | 'note' | 'example'; text: string }
  | { type: 'glossary'; term: string; definition: string };

export type QuizQuestion = {
  text: string;
  type: 'multiple_choice' | 'true_false';
  options: string[];
  correct_index: number;
  explanation: string;
};

export type GeneratedLesson = {
  title: string;
  learning_objectives: string[];
  blocks: Block[];
  quiz: { title: string; questions: QuizQuestion[] };
  references: string[];
};

export type Issue = { code: string; severity: 'error' | 'warning'; path: string | null };
export type ApprovedSource = { id: string; title: string; url?: string | null };

export type DraftSummary = {
  id: string;
  status: DraftStatus;
  topic: string;
  level: string;
  language: string;
  title: string | null;
  error_code: string | null;
  provider: string;
  model: string | null;
  created_at: string;
};

export type Draft = DraftSummary & {
  learning_objectives: string[];
  content_types: string[];
  approved_sources: ApprovedSource[];
  content: GeneratedLesson | null;
  issues: Issue[];
  raw_output: string | null;
  prompt_version: string;
  prompt_hash: string;
  schema_version: string;
  attempts: number;
  input_tokens: number | null;
  output_tokens: number | null;
  reviewed_at: string | null;
  published_lesson_id: string | null;
};

export type GenerationInput = {
  topic: string;
  level: 'beginner' | 'intermediate' | 'advanced';
  language: 'en' | 'pt-BR';
  learning_objectives: string[];
  content_types: string[];
  approved_sources: ApprovedSource[];
};

export type PublishInput = { module_slug: string; lesson_slug: string; order?: number };
