vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { CompleteMissionButton } from '@/components/CompleteMissionButton';
import { mockFetch, push, refresh, renderWithIntl } from './helpers';

describe('CompleteMissionButton', () => {
  beforeEach(() => {
    push.mockClear();
    refresh.mockClear();
  });

  it('is disabled with an explanation while requirements are unmet', () => {
    renderWithIntl(<CompleteMissionButton missionId="m1" completed={false} canComplete={false} />);
    expect(screen.getByRole('button', { name: 'Complete mission' })).toBeDisabled();
    expect(screen.getByText(/Finish the requirements above/)).toBeInTheDocument();
  });

  it('completes the mission and announces XP and new achievements', async () => {
    const fetchMock = mockFetch(200, { status: 'completed', xp_awarded: 150, total_xp: 190, new_achievements: ['first_mission'] });
    renderWithIntl(<CompleteMissionButton missionId="m1" completed={false} canComplete />);
    await userEvent.click(screen.getByRole('button', { name: 'Complete mission' }));
    const status = await screen.findByRole('status');
    expect(status).toHaveTextContent('You earned 150 XP.');
    expect(status).toHaveTextContent('Mission Accomplished'); // achievement code localized, not shown raw
    expect(fetchMock).toHaveBeenCalledWith('/api/missions/m1/complete', expect.objectContaining({ method: 'POST' }));
    expect(refresh).toHaveBeenCalled();
  });

  it('explains when the server says the mission is not available', async () => {
    mockFetch(409, { code: 'not_available' });
    renderWithIntl(<CompleteMissionButton missionId="m1" completed={false} canComplete />);
    await userEvent.click(screen.getByRole('button', { name: 'Complete mission' }));
    expect(await screen.findByRole('alert')).toHaveTextContent("isn't available yet");
    expect(screen.getByRole('button', { name: 'Complete mission' })).toBeEnabled();
  });

  it('shows the completed state in pt-BR', () => {
    renderWithIntl(<CompleteMissionButton missionId="m1" completed canComplete={false} />, 'pt-BR');
    expect(screen.getByRole('status')).toHaveTextContent('Você já concluiu esta missão.');
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
  });
});
