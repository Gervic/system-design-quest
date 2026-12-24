export type Profile = {
  id: string;
  username: string;
  display_name: string | null;
  language: string;
  current_career_level: string;
  total_xp: number;
};

export type Me = {
  id: string;
  email: string;
  is_active: boolean;
  is_admin?: boolean;
  profile: Profile | null;
};

export type LessonStatus = 'not_started' | 'in_progress' | 'completed';

export type LessonSummary = { id: string; slug: string; title: string; status: LessonStatus };
export type ModuleOut = { id: string; slug: string; name: string; description: string | null; lessons: LessonSummary[] };
export type TrackOut = { id: string; slug: string; name: string; description: string | null; modules: ModuleOut[] };

export type ContentBlock =
  | { type: 'heading'; text: string }
  | { type: 'paragraph'; text: string }
  | { type: 'list'; items: string[] }
  | { type: 'callout'; variant: 'analogy' | 'note' | 'example'; text: string }
  | { type: 'glossary'; term: string; definition: string };

export type LessonOut = {
  id: string;
  slug: string;
  title: string;
  language: string;
  content: { schema_version: 1; learning_objectives: string[]; blocks: ContentBlock[] };
  status: LessonStatus;
  quiz: { id: string; title: string | null } | null;
};

export type QuestionOut = { id: string; text: string; type: string; options: string[] };
export type QuizOut = { id: string; title: string | null; lesson_id: string; questions: QuestionOut[] };

export type QuestionResult = { question_id: string; correct: boolean; correct_option: number; explanation: string | null };
export type AttemptOut = {
  id: string;
  score: number;
  passed: boolean;
  xp_awarded: number;
  total_xp: number;
  results: QuestionResult[];
};
export type LessonCompleteOut = { status: 'completed'; xp_awarded: number; total_xp: number };

export type ProgressOut = {
  total_xp: number;
  current_career_level: string;
  level: number;
  xp_into_level: number;
  xp_per_level: number;
  next_career_level: string | null;
  xp_to_next_career_level: number | null;
  lessons_completed: number;
  lessons_total: number;
  completed_lesson_ids: string[];
  passed_quiz_ids: string[];
};

export type MissionStatus = 'completed' | 'available' | 'locked' | 'coming_soon';
export type RequirementOut = { kind: 'unlock' | 'completion'; type: string; value: string; met: boolean };
export type MissionOut = {
  id: string;
  slug: string;
  title: string;
  description: string | null;
  order: number;
  xp_reward: number;
  status: MissionStatus;
  scenario: string | null;
  requirements: RequirementOut[];
};
export type MissionCompleteOut = { status: 'completed'; xp_awarded: number; total_xp: number; new_achievements: string[] };

export type AchievementOut = {
  id: string;
  code: string | null;
  name: string;
  description: string | null;
  unlocked: boolean;
  unlocked_at: string | null;
};
export type XPEventOut = { id: string; event_type: string; xp_amount: number; description: string | null; created_at: string };
