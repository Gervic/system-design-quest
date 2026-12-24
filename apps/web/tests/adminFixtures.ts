import type { Draft, GeneratedLesson } from '@/lib/admin/types';

export const lesson = (over: Partial<GeneratedLesson> = {}): GeneratedLesson => ({
  title: 'Load Balancing',
  learning_objectives: ['Explain what a load balancer does'],
  blocks: [
    { type: 'heading', text: 'Sharing the work' },
    { type: 'paragraph', text: 'A load balancer shares requests between servers.' },
    { type: 'glossary', term: 'Load balancer', definition: 'Spreads requests across servers.' },
    { type: 'callout', variant: 'analogy', text: 'Like a host seating guests. Only an analogy.' },
  ],
  quiz: {
    title: 'Check your understanding',
    questions: [
      { text: 'What does a load balancer do?', type: 'multiple_choice', options: ['Shares requests', 'Stores data', 'Draws diagrams'], correct_index: 0, explanation: 'It spreads requests.' },
      { text: 'A load balancer helps when there are many servers.', type: 'true_false', options: ['True', 'False'], correct_index: 0, explanation: 'Yes.' },
    ],
  },
  references: ['src1'],
  ...over,
});

export const draft = (over: Partial<Draft> = {}): Draft => ({
  id: 'draft-1', status: 'ready_for_review', topic: 'load-balancing', level: 'beginner', language: 'en', title: 'Load Balancing',
  error_code: null, provider: 'fake', model: 'fake-content-1', created_at: '2026-01-01T10:00:00Z',
  learning_objectives: ['Explain what a load balancer does'], content_types: ['text', 'analogy', 'quiz'],
  approved_sources: [{ id: 'src1', title: 'Internal primer' }], content: lesson(), issues: [], raw_output: null,
  prompt_version: 'lesson-gen-1', prompt_hash: 'a'.repeat(64), schema_version: '1.0', attempts: 1, input_tokens: 100, output_tokens: 200,
  reviewed_at: null, published_lesson_id: null, ...over,
});
