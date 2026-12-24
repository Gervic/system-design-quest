vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QuizForm } from '@/components/QuizForm';
import type { AttemptOut, QuizOut } from '@/lib/api/types';
import { mockFetch, push, renderWithIntl } from './helpers';

const quiz: QuizOut = {
  id: 'quiz-1',
  title: 'Quiz',
  lesson_id: 'l1',
  questions: [
    { id: 'q1', text: 'Which is the client?', type: 'multiple_choice', options: ['Browser', 'Server'] },
    { id: 'q2', text: 'Servers are always on?', type: 'true_false', options: ['True', 'False'] },
  ],
};

const attempt = (over: Partial<AttemptOut> = {}): AttemptOut => ({
  id: 'a1',
  completed_at: '2026-01-01T00:00:00Z',
  score: 1,
  passed: true,
  xp_awarded: 30,
  total_xp: 30,
  results: [
    { question_id: 'q1', correct: true, correct_option: 0, explanation: 'The browser is the client.' },
    { question_id: 'q2', correct: true, correct_option: 0, explanation: 'Servers wait for requests.' },
  ],
  ...over,
});

async function answer(user: ReturnType<typeof userEvent.setup>, q1: string, q2: string) {
  await user.click(screen.getByRole('radio', { name: q1 }));
  await user.click(screen.getByRole('radio', { name: q2 }));
}

describe('QuizForm', () => {
  beforeEach(() => push.mockClear());

  it('groups each question in a fieldset with a legend', () => {
    renderWithIntl(<QuizForm quiz={quiz} />);
    expect(screen.getByRole('group', { name: /Which is the client/ })).toBeInTheDocument();
    expect(screen.getAllByRole('radio')).toHaveLength(4);
  });

  it('requires every question to be answered before calling the API', async () => {
    const fetchMock = mockFetch(200, attempt());
    const user = userEvent.setup();
    renderWithIntl(<QuizForm quiz={quiz} />);
    await user.click(screen.getByRole('radio', { name: 'Browser' }));
    await user.click(screen.getByRole('button', { name: 'Check answers' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Answer every question before checking.');
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('sends the answers, then shows explanations and XP when passed', async () => {
    const fetchMock = mockFetch(200, attempt());
    const user = userEvent.setup();
    renderWithIntl(<QuizForm quiz={quiz} />);
    await answer(user, 'Browser', 'True');
    await user.click(screen.getByRole('button', { name: 'Check answers' }));

    expect(await screen.findByText('The browser is the client.')).toBeInTheDocument();
    expect(screen.getByText('Servers wait for requests.')).toBeInTheDocument();
    expect(screen.getByRole('status')).toHaveTextContent('Well done! You got 2 of 2 right.');
    expect(screen.getByRole('status')).toHaveTextContent('+30 XP');
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ answers: { q1: '0', q2: '0' } });
    expect(screen.queryByRole('button', { name: 'Try again' })).not.toBeInTheDocument();
  });

  it('shows text (not only color) for wrong answers and lets the learner retry', async () => {
    mockFetch(
      200,
      attempt({
        passed: false,
        score: 0,
        xp_awarded: 0,
        results: [
          { question_id: 'q1', correct: false, correct_option: 0, explanation: 'Think about what the user touches.' },
          { question_id: 'q2', correct: false, correct_option: 0, explanation: 'They run continuously.' },
        ],
      }),
    );
    const user = userEvent.setup();
    renderWithIntl(<QuizForm quiz={quiz} />);
    await answer(user, 'Server', 'False');
    await user.click(screen.getByRole('button', { name: 'Check answers' }));

    expect(await screen.findAllByText('Incorrect')).toHaveLength(2);
    expect(screen.getAllByText(/Correct answer/)).toHaveLength(2);
    expect(screen.getAllByText(/Your answer/)).toHaveLength(2);
    expect(screen.queryByText(/XP/)).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Try again' }));
    expect(screen.getByRole('button', { name: 'Check answers' })).toBeInTheDocument();
    expect(screen.getAllByRole('radio').every((r) => !(r as HTMLInputElement).disabled)).toBe(true);
  });

  it('shows a retryable error when the server is unreachable', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network')));
    const user = userEvent.setup();
    renderWithIntl(<QuizForm quiz={quiz} />);
    await answer(user, 'Browser', 'True');
    await user.click(screen.getByRole('button', { name: 'Check answers' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(/couldn't reach the server/i);
    expect(screen.getByRole('button', { name: 'Check answers' })).toBeEnabled();
  });

  it('sends the learner to login when the session expired', async () => {
    mockFetch(401, { code: 'unauthorized' });
    const user = userEvent.setup();
    renderWithIntl(<QuizForm quiz={quiz} />);
    await answer(user, 'Browser', 'True');
    await user.click(screen.getByRole('button', { name: 'Check answers' }));
    await waitFor(() => expect(push).toHaveBeenCalledWith('/login'));
  });

  it('renders in pt-BR', () => {
    renderWithIntl(<QuizForm quiz={quiz} />, 'pt-BR');
    expect(screen.getByRole('button', { name: 'Conferir respostas' })).toBeInTheDocument();
  });
});
