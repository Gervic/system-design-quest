vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { screen, within } from '@testing-library/react';
import { SimulationResult } from '@/components/simulation/SimulationResult';
import { renderWithIntl } from './helpers';
import { overloadedRun, run } from './simulationFixtures';

describe('SimulationResult', () => {
  it('explains a failing run with text (not only colour), the bottleneck, its cause and a recommendation', () => {
    renderWithIntl(<SimulationResult run={overloadedRun()} />);
    expect(screen.getByText(/Failing/)).toBeInTheDocument();
    expect(screen.getByText('The system loses most requests in this scenario.')).toBeInTheDocument();
    expect(screen.getByText(/API Server receives 300\/s but can handle 60\/s, so about 240\/s are lost/)).toBeInTheDocument();
    expect(screen.getByText('it reached its capacity')).toBeInTheDocument();
    expect(screen.getByText(/Put a load balancer in front of API Server/)).toBeInTheDocument();
    const table = screen.getByRole('table');
    expect(within(table).getByRole('rowheader', { name: 'API Server' })).toBeInTheDocument();
    expect(within(table).getByText(/Overloaded/)).toBeInTheDocument();
  });

  it('shows a healthy run with no bottlenecks and the model assumptions', () => {
    renderWithIntl(<SimulationResult run={run()} />);
    expect(screen.getByText('The system handles this scenario.')).toBeInTheDocument();
    expect(screen.getByText(/No bottlenecks found/)).toBeInTheDocument();
    expect(screen.getByText(/Traffic is constant/)).toBeInTheDocument();
    expect(screen.getByText(/Engine 1.0.0 · run abcdef12/)).toBeInTheDocument();
  });

  it('is localized in Portuguese', () => {
    renderWithIntl(<SimulationResult run={overloadedRun()} />, 'pt-BR');
    expect(screen.getByText('O sistema perde a maioria das requisições neste cenário.')).toBeInTheDocument();
    expect(screen.getByText(/API Server recebe 300\/s, mas só consegue atender 60\/s/)).toBeInTheDocument();
    expect(screen.getByText(/Sobrecarregado/)).toBeInTheDocument();
  });

  it('never renders unknown codes as HTML', () => {
    const r = run({}, { recommendations: [{ code: '<img src=x onerror=alert(1)>', params: {} }] });
    const { container } = renderWithIntl(<SimulationResult run={r} />);
    expect(container.querySelector('img')).toBeNull();
  });
});
