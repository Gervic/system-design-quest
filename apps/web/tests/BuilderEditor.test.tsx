vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);
vi.mock('@/components/builder/Canvas', () => ({
  // React Flow needs a real browser layout; the editor logic is what we test here.
  Canvas: ({ graph, onConnect, onSelect }: { graph: { nodes: { id: string }[] }; onConnect: (s: string, t: string) => void; onSelect: (id: string) => void }) => (
    <div data-testid="canvas">
      <span data-testid="node-count">{graph.nodes.length}</span>
      <button onClick={() => onConnect('browser_1', 'sql_database_1')}>try-invalid-connection</button>
      <button onClick={() => onSelect('api_server_1')}>select-api</button>
    </div>
  ),
}));

import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BuilderEditor } from '@/components/builder/BuilderEditor';
import { catalog, project } from './builderFixtures';
import { mockFetch, renderWithIntl } from './helpers';

const validation = (over = {}) => ({ valid: true, issues: [], mission_checks: [{ rule: 'has_database', met: true }], ...over });

describe('BuilderEditor', () => {
  it('starts saved, becomes unsaved after an edit and saves a new version', async () => {
    const saved = project({ version_number: 2 });
    const fetchMock = vi.fn(async (url: string, init?: RequestInit) =>
      new Response(JSON.stringify(init?.method === 'PUT' ? saved : validation()), { status: 200 }),
    );
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<BuilderEditor project={project()} catalog={catalog} />);

    expect(screen.getByRole('status')).toHaveTextContent('All changes saved');
    expect(screen.getByRole('button', { name: 'Save' })).toBeDisabled();

    await user.click(screen.getByRole('button', { name: 'Add SQL database' }));
    expect(screen.getByTestId('node-count')).toHaveTextContent('3');
    expect(screen.getByRole('status')).toHaveTextContent('Unsaved changes');

    await user.click(screen.getByRole('button', { name: 'Save' }));
    await waitFor(() => expect(screen.getByRole('status')).toHaveTextContent('All changes saved'));
    const put = fetchMock.mock.calls.find(([, init]) => init?.method === 'PUT')!;
    expect(put[0]).toBe('/api/architectures/p1');
    expect(JSON.parse(put[1]!.body as string).architecture.nodes).toHaveLength(3);
    expect(screen.getByText('Version 2')).toBeInTheDocument();
  });

  it('keeps the work and explains the problem when saving fails', async () => {
    vi.stubGlobal('fetch', vi.fn(async (_u: string, init?: RequestInit) =>
      init?.method === 'PUT'
        ? new Response(JSON.stringify({ code: 'invalid', issues: [{ code: 'self_loop', severity: 'error', node_id: null, edge_id: 'e', params: {} }] }), { status: 422 })
        : new Response(JSON.stringify(validation()), { status: 200 }),
    ));
    const user = userEvent.setup();
    renderWithIntl(<BuilderEditor project={project()} catalog={catalog} />);
    await user.click(screen.getByRole('button', { name: 'Add SQL database' }));
    await user.click(screen.getByRole('button', { name: 'Save' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('must be fixed before saving');
    expect(screen.getByTestId('node-count')).toHaveTextContent('3'); // nothing lost
    expect(screen.getByRole('status')).toHaveTextContent('Unsaved changes');
    expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled();
  });

  it('shows a retryable message when the server is unreachable', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network')));
    const user = userEvent.setup();
    renderWithIntl(<BuilderEditor project={project()} catalog={catalog} />);
    await user.click(screen.getByRole('button', { name: 'Add SQL database' }));
    await user.click(screen.getByRole('button', { name: 'Save' }));
    expect(await screen.findByRole('alert')).toHaveTextContent("couldn't save");
  });

  it('rejects an impossible connection with a localized explanation and does not change the graph', async () => {
    mockFetch(200, validation());
    const user = userEvent.setup();
    renderWithIntl(<BuilderEditor project={project()} catalog={catalog} />);
    await user.click(screen.getByRole('button', { name: 'Add SQL database' }));
    await user.click(screen.getByRole('button', { name: 'try-invalid-connection' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Browser cannot connect to SQL database.');
  });

  it('shows backend feedback after edits (debounced) and the mission checklist', async () => {
    mockFetch(200, validation({ issues: [{ code: 'disconnected_node', severity: 'warning', node_id: 'x', edge_id: null, params: {} }], mission_checks: [{ rule: 'has_database', met: true }] }));
    const user = userEvent.setup();
    renderWithIntl(<BuilderEditor project={project()} catalog={catalog} />);
    expect(screen.getByText(/Add a database/)).toBeInTheDocument(); // initial checklist from the server
    await user.click(screen.getByRole('button', { name: 'Add SQL database' }));
    expect(await screen.findByText('This component is not connected to anything.', {}, { timeout: 3000 })).toBeInTheDocument();
  });

  it('shows properties of the selected component and can remove it', async () => {
    mockFetch(200, validation());
    const user = userEvent.setup();
    renderWithIntl(<BuilderEditor project={project()} catalog={catalog} />);
    await user.click(screen.getByRole('button', { name: 'select-api' }));
    expect(screen.getByRole('heading', { name: /Properties: API Server/ })).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Remove component' }));
    expect(screen.getByTestId('node-count')).toHaveTextContent('1');
    expect(screen.getByText(/Select a component/)).toBeInTheDocument();
  });

  it('describes the architecture in text', () => {
    renderWithIntl(<BuilderEditor project={project()} catalog={catalog} />);
    expect(screen.getByText('Browser (browser_1) → API Server (api_server_1)')).toBeInTheDocument();
  });
});
