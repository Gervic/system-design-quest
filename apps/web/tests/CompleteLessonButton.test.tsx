vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { CompleteLessonButton } from '@/components/CompleteLessonButton';
import { mockFetch, push, refresh, renderWithIntl } from './helpers';

describe('CompleteLessonButton', () => {
  beforeEach(() => {
    push.mockClear();
    refresh.mockClear();
  });

  it('completes the lesson and shows the XP earned', async () => {
    const fetchMock = mockFetch(200, { status: 'completed', xp_awarded: 20, total_xp: 20 });
    renderWithIntl(<CompleteLessonButton lessonId="l1" completed={false} />);
    await userEvent.click(screen.getByRole('button', { name: 'Mark lesson as complete' }));
    expect(await screen.findByRole('status')).toHaveTextContent('You earned 20 XP!');
    expect(fetchMock).toHaveBeenCalledWith('/api/learning/lessons/l1/complete', expect.objectContaining({ method: 'POST' }));
    expect(refresh).toHaveBeenCalled();
  });

  it('shows a friendly message when already completed', () => {
    renderWithIntl(<CompleteLessonButton lessonId="l1" completed />);
    expect(screen.getByRole('status')).toHaveTextContent('already completed');
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
  });

  it('keeps the button usable after a failure', async () => {
    mockFetch(503, { code: 'unavailable' });
    renderWithIntl(<CompleteLessonButton lessonId="l1" completed={false} />);
    await userEvent.click(screen.getByRole('button', { name: 'Mark lesson as complete' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(/couldn't reach the server/i);
    await waitFor(() => expect(screen.getByRole('button')).toBeEnabled());
  });
});
