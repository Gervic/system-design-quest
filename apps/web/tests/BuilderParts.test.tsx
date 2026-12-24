import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { ArchitectureText } from '@/components/builder/ArchitectureText';
import { FeedbackPanel } from '@/components/builder/FeedbackPanel';
import { Palette } from '@/components/builder/Palette';
import { PropertiesPanel } from '@/components/builder/PropertiesPanel';
import { addNode } from '@/lib/builder/graph';
import { catalog, project } from './builderFixtures';
import { renderWithIntl } from './helpers';

const graph = project().architecture;
const withDb = addNode(graph, catalog.find((c) => c.type === 'sql_database')!).graph;

describe('Palette', () => {
  it('exposes every component as a real button with an accessible name', async () => {
    const onAdd = vi.fn();
    renderWithIntl(<Palette catalog={catalog} onAdd={onAdd} />);
    await userEvent.click(screen.getByRole('button', { name: 'Add SQL database' }));
    expect(onAdd).toHaveBeenCalledWith(expect.objectContaining({ type: 'sql_database' }));
    expect(screen.getAllByRole('button')).toHaveLength(catalog.length);
  });

  it('labels components that are not part of the simulation yet, and localizes names', () => {
    renderWithIntl(<Palette catalog={catalog} onAdd={vi.fn()} />, 'pt-BR');
    expect(screen.getByRole('button', { name: 'Adicionar Fila de mensagens' })).toHaveTextContent('Apenas visual');
  });
});

describe('PropertiesPanel', () => {
  const base = { graph: withDb, catalog, onConfig: vi.fn(), onConnect: vi.fn(), onDelete: vi.fn(), onDisconnect: vi.fn() };

  it('asks the learner to select a component when nothing is selected', () => {
    renderWithIntl(<PropertiesPanel {...base} node={null} />);
    expect(screen.getByText(/Select a component/)).toBeInTheDocument();
  });

  it('shows the educational description and a labelled, unit-aware setting', async () => {
    const onConfig = vi.fn();
    renderWithIntl(<PropertiesPanel {...base} onConfig={onConfig} node={withDb.nodes[1]} />);
    expect(screen.getByText(/receives requests/)).toBeInTheDocument();
    const field = screen.getByLabelText(/Capacity/);
    expect(field).toHaveAccessibleName('Capacity (requests/second)');
    await userEvent.clear(field);
    await userEvent.type(field, '2500');
    expect(onConfig).toHaveBeenLastCalledWith('api_server_1', 'capacity_rps', 2500);
  });

  it('does not push a value while the field is empty', async () => {
    const onConfig = vi.fn();
    renderWithIntl(<PropertiesPanel {...base} onConfig={onConfig} node={withDb.nodes[1]} />);
    await userEvent.clear(screen.getByLabelText(/Capacity/));
    expect(onConfig).not.toHaveBeenCalled();
  });

  it('renders enum settings as a select', async () => {
    const lb = addNode(withDb, catalog.find((c) => c.type === 'load_balancer')!);
    const onConfig = vi.fn();
    renderWithIntl(<PropertiesPanel {...base} graph={lb.graph} onConfig={onConfig} node={lb.graph.nodes.at(-1)!} />);
    await userEvent.selectOptions(screen.getByLabelText('Algorithm'), 'least_connections');
    expect(onConfig).toHaveBeenCalledWith('load_balancer_1', 'algorithm', 'least_connections');
  });

  it('offers a keyboard-friendly way to connect, listing only valid targets', async () => {
    const onConnect = vi.fn();
    renderWithIntl(<PropertiesPanel {...base} onConnect={onConnect} node={withDb.nodes[1]} />);
    const select = screen.getByLabelText('Connect to');
    expect(screen.getAllByRole('option').map((o) => o.textContent)).toEqual(['Choose a component…', 'SQL database (sql_database_1)']);
    expect(screen.getByRole('button', { name: 'Add connection' })).toBeDisabled();
    await userEvent.selectOptions(select, 'sql_database_1');
    await userEvent.click(screen.getByRole('button', { name: 'Add connection' }));
    expect(onConnect).toHaveBeenCalledWith('api_server_1', 'sql_database_1');
  });

  it('lists the connections of the component and removes one without the mouse', async () => {
    const onDisconnect = vi.fn();
    const edge = withDb.edges[0];
    renderWithIntl(<PropertiesPanel {...base} onDisconnect={onDisconnect} node={withDb.nodes.find((n) => n.id === edge.source)!} />);
    expect(screen.getByRole('heading', { name: 'Connections of this component' })).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: /^Remove the connection Browser \(browser_1\) → API Server \(api_server_1\)$/ }));
    expect(onDisconnect).toHaveBeenCalledWith(edge.id);
  });

  it('shows no connections section for a component without connections', () => {
    renderWithIntl(<PropertiesPanel {...base} node={withDb.nodes[2]} />);
    expect(screen.queryByRole('heading', { name: 'Connections of this component' })).not.toBeInTheDocument();
  });

  it('explains when nothing can be connected and lets the learner remove the component', async () => {
    const onDelete = vi.fn();
    renderWithIntl(<PropertiesPanel {...base} onDelete={onDelete} node={withDb.nodes[2]} />);
    expect(screen.getByText(/No other component can receive/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: 'Remove component' }));
    expect(onDelete).toHaveBeenCalledWith('sql_database_1');
  });
});

describe('FeedbackPanel', () => {
  const issue = (over = {}) => ({ code: 'x', severity: 'error' as const, node_id: null, edge_id: null, params: {}, ...over });

  it('turns issue codes and params into localized, named messages', () => {
    renderWithIntl(
      <FeedbackPanel
        issues={[
          issue({ code: 'connection_not_allowed', params: { source_type: 'browser', target_type: 'sql_database' } }),
          issue({ code: 'no_client', severity: 'warning' }),
          issue({ code: 'something_new', severity: 'warning' }),
        ]}
        checks={[]} checking={false} unavailable={false} showChecklist={false}
      />,
    );
    expect(screen.getByText('Browser cannot connect to SQL database.')).toBeInTheDocument();
    expect(screen.getByText(/There is no client yet/)).toBeInTheDocument();
    expect(screen.getByText('There is a problem with this architecture.')).toBeInTheDocument(); // unknown codes degrade gracefully
    expect(screen.getByText('Problems to fix')).toBeInTheDocument();
    expect(screen.getByText('Suggestions')).toBeInTheDocument();
  });

  it('shows the mission checklist with text, not only symbols', () => {
    renderWithIntl(
      <FeedbackPanel issues={[]} checks={[{ rule: 'has_client', met: true }, { rule: 'has_database', met: false }]}
        checking={false} unavailable={false} showChecklist />,
    );
    expect(screen.getByText(/Add a client/)).toBeInTheDocument();
    expect(screen.getByText(/Done/)).toBeInTheDocument();
    expect(screen.getByText(/Not done yet/)).toBeInTheDocument();
  });

  it.each([
    [{ checking: false, unavailable: false }, /No problems found/],
    [{ checking: true, unavailable: false }, /Checking/],
    [{ checking: false, unavailable: true }, /Couldn't check the architecture/],
  ])('handles the %j state', (state, text) => {
    renderWithIntl(<FeedbackPanel issues={[]} checks={[]} showChecklist={false} {...state} />);
    expect(screen.getByText(text)).toBeInTheDocument();
  });
});

describe('ArchitectureText', () => {
  it('describes components and connections in words', () => {
    renderWithIntl(<ArchitectureText graph={graph} />);
    expect(screen.getByText('Browser (browser_1)')).toBeInTheDocument();
    expect(screen.getByText('Browser (browser_1) → API Server (api_server_1)')).toBeInTheDocument();
  });

  it('has an empty state and is localized', () => {
    renderWithIntl(<ArchitectureText graph={{ schema_version: '1.0', nodes: [], edges: [] }} />, 'pt-BR');
    expect(screen.getByText('Ainda sem componentes.')).toBeInTheDocument();
    expect(screen.getByText('Ainda sem conexões.')).toBeInTheDocument();
  });
});
