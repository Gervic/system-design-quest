const refresh = vi.fn();
vi.mock('@/i18n/routing', async () => {
  const mod = await import('./routingMock');
  return { ...mod.routingMock, useRouter: () => ({ push: vi.fn(), refresh, replace: vi.fn() }) };
});

import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { SimulationWorkspace, parseLoad } from '@/components/simulation/SimulationWorkspace';
import { renderWithIntl } from './helpers';
import { overloadedRun, run } from './simulationFixtures';

const scenarios = [
  { id: '1', slug: 'steady-traffic', version: 1, name: 'x', description: null, requests_per_second: 300, failed_components: [] },
  { id: '2', slug: 'traffic-spike', version: 1, name: 'y', description: null, requests_per_second: 3000, failed_components: [] },
];
const summary = (r: ReturnType<typeof run>) => ({ ...r, result: undefined });

describe('parseLoad', () => {
  it('accepts empty or whole numbers in range and rejects the rest', () => {
    expect(parseLoad('')).toEqual({ ok: true, value: undefined });
    expect(parseLoad(' 500 ')).toEqual({ ok: true, value: 500 });
    for (const bad of ['0', '100001', '-5', '1.5', 'abc', '1e3']) expect(parseLoad(bad)).toEqual({ ok: false });
  });
});

describe('SimulationWorkspace', () => {
  beforeEach(() => refresh.mockClear());

  it('runs the selected scenario with an optional load and shows the result', async () => {
    const fetchMock = vi.fn(async () => new Response(JSON.stringify(overloadedRun()), { status: 201 }));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[]} />);
    await user.click(screen.getByRole('radio', { name: /Traffic spike/ }));
    await user.type(screen.getByLabelText(/Requests per second/), '5000');
    await user.click(screen.getByRole('button', { name: 'Run simulation' }));
    await waitFor(() => expect(screen.getByText('The system loses most requests in this scenario.')).toBeInTheDocument());
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe('/api/simulations/run');
    expect(JSON.parse(init.body as string)).toEqual({ architecture_id: 'arch-1', scenario_slug: 'traffic-spike', requests_per_second: 5000 });
    expect(refresh).toHaveBeenCalled();
  });

  it('preselects the requested scenario and ignores unknown ones', () => {
    const { unmount } = renderWithIntl(
      <SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[]} initialScenario="traffic-spike" />,
    );
    expect(screen.getByRole('radio', { name: /Traffic spike/ })).toBeChecked();
    unmount();
    renderWithIntl(<SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[]} initialScenario="nope" />);
    expect(screen.getByRole('radio', { name: /Normal traffic/ })).toBeChecked();
  });

  it('rejects an invalid load without calling the API', async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[]} />);
    await user.type(screen.getByLabelText(/Requests per second/), '0');
    await user.click(screen.getByRole('button', { name: 'Run simulation' }));
    expect(screen.getByText(/whole number between 1 and 100,000/)).toBeInTheDocument();
    expect(screen.getByLabelText(/Requests per second/)).toHaveAttribute('aria-invalid', 'true');
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('explains a cyclic design and keeps the form usable', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({ code: 'cycle_not_supported' }), { status: 422 })));
    const user = userEvent.setup();
    renderWithIntl(<SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[]} />);
    await user.click(screen.getByRole('button', { name: 'Run simulation' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(/loop/);
    expect(screen.getByRole('button', { name: 'Run simulation' })).toBeEnabled();
  });

  it('shows a generic error when the service is down', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => { throw new Error('down'); }));
    const user = userEvent.setup();
    renderWithIntl(<SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[]} />);
    await user.click(screen.getByRole('button', { name: 'Run simulation' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(/unavailable/);
  });

  it('compares two selected runs, older first, and requires exactly two', async () => {
    const older = overloadedRun({ id: 'old', created_at: '2026-01-01T10:00:00Z' });
    const newer = run({ id: 'new', created_at: '2026-01-02T10:00:00Z', architecture_version_number: 2 });
    vi.stubGlobal('fetch', vi.fn(async (url: string) => new Response(JSON.stringify(url.endsWith('/old') ? older : newer), { status: 200 })));
    const user = userEvent.setup();
    // History is listed newest first, so the selection order is "new" then "old".
    renderWithIntl(<SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[summary(newer), summary(older)] as never} />);
    await user.click(screen.getByRole('button', { name: 'Compare selected runs' }));
    expect(screen.getByText('Select exactly two runs.')).toBeInTheDocument();
    const boxes = screen.getAllByRole('checkbox');
    await user.click(boxes[0]);
    await user.click(boxes[1]);
    await user.click(screen.getByRole('button', { name: 'Compare selected runs' }));
    const section = await screen.findByRole('region', { name: 'Before and after' });
    expect(section).toHaveTextContent('20%');
    expect(section).toHaveTextContent('100%');
    expect(section).toHaveTextContent('(better)');
    expect(section).toHaveTextContent(/No longer a bottleneck: API Server/);
  });

  it('shows an empty history message', () => {
    renderWithIntl(<SimulationWorkspace architectureId="arch-1" scenarios={scenarios} history={[]} />);
    expect(screen.getByText(/No runs yet/)).toBeInTheDocument();
  });
});
