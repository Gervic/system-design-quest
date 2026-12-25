const push = vi.fn();
vi.mock('@/i18n/routing', async () => {
  const mod = await import('./routingMock');
  return { ...mod.routingMock, useRouter: () => ({ push, refresh: vi.fn(), replace: vi.fn() }) };
});

import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MAX_CHARS, MentorPanel } from '@/components/mentor/MentorPanel';
import { renderWithIntl } from './helpers';

const reply = (over = {}) => ({
  session_id: 'sess-1',
  reply: {
    kind: 'socratic', text: "Let's take it one small step at a time. The simulation shows an overloaded API server.",
    questions: ['What happens to the requests the API server cannot handle?', 'How could the work be shared?'],
    hint_level: 0, focus: 'bottleneck_overloaded',
    grounded_on: ['focus:bottleneck_overloaded', 'level:beginner', 'mission:build-first-app', 'simulation_outcome:failing', 'weird:code', 'focus:<script>'],
    source: 'rule_based', is_evaluation: false, ...over,
  },
});

const ok = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const setup = () => renderWithIntl(<MentorPanel architectureId="arch-1" missionId="mis-1" />);

describe('MentorPanel', () => {
  beforeEach(() => push.mockClear());

  it('sends the message with its context, shows the reply apart from the grounding facts and keeps the session', async () => {
    const fetchMock = vi.fn(async () => ok(reply()));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    setup();
    expect(screen.getByText(/never grades your work or gives XP/)).toBeInTheDocument();
    await user.type(screen.getByLabelText('Your message'), 'I added a cache');
    await user.click(screen.getByRole('button', { name: 'Send' }));

    const log = screen.getByRole('log', { name: 'Conversation with the mentor' });
    await within(log).findByText(/overloaded API server/);
    expect(within(log).getByText('I added a cache')).toBeInTheDocument();
    expect(within(log).getByText('What happens to the requests the API server cannot handle?')).toBeInTheDocument();
    // Deterministic facts are listed separately, localized, and unknown codes are dropped.
    expect(log).toHaveTextContent('Topic: an overloaded component');
    expect(log).toHaveTextContent('Latest simulation: failing');
    expect(log).toHaveTextContent('Mission: Build Your First App');
    expect(log).not.toHaveTextContent('weird');
    expect(log).not.toHaveTextContent('script');

    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe('/api/mentor/messages');
    expect(JSON.parse(init.body as string)).toEqual({ message: 'I added a cache', mission_id: 'mis-1', architecture_id: 'arch-1', language: 'en' });
    expect(screen.getByLabelText('Your message')).toHaveValue('');

    await user.type(screen.getByLabelText('Your message'), 'and a queue');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
    expect(JSON.parse((fetchMock.mock.calls[1] as unknown as [string, RequestInit])[1].body as string)).toEqual({
      message: 'and a queue', session_id: 'sess-1', mission_id: 'mis-1', architecture_id: 'arch-1', language: 'en',
    });
  });

  it('asks for hints with a localized message and shows the hint level', async () => {
    const fetchMock = vi.fn(async () => ok(reply({ kind: 'hint', hint_level: 2, questions: [] })));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    setup();
    await user.click(screen.getByRole('button', { name: 'Give me a hint' }));
    expect(await screen.findByText(/Hint 2 of 3/)).toBeInTheDocument();
    expect(JSON.parse((fetchMock.mock.calls[0] as unknown as [string, RequestInit])[1].body as string).message).toBe('I need a hint');
    await user.click(screen.getByRole('button', { name: 'Show me the answer' }));
    expect(JSON.parse((fetchMock.mock.calls[1] as unknown as [string, RequestInit])[1].body as string).message).toBe('Just tell me the answer');
  });

  it('works in Portuguese', async () => {
    const fetchMock = vi.fn(async () => ok(reply()));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<MentorPanel architectureId="arch-1" missionId={null} />, 'pt-BR');
    expect(screen.getByText(/nunca avalia o seu trabalho nem dá XP/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Quero uma dica' }));
    expect(await screen.findByText('Assunto: um componente sobrecarregado')).toBeInTheDocument();
    const body = JSON.parse((fetchMock.mock.calls[0] as unknown as [string, RequestInit])[1].body as string);
    expect(body).toEqual({ message: 'Preciso de uma dica', architecture_id: 'arch-1', language: 'pt-BR' });
  });

  it('never renders mentor or learner text as HTML', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ok(reply({ text: '<img src=x onerror=alert(1)>hi', questions: ['<b>q</b>'] }))));
    const user = userEvent.setup();
    const { container } = setup();
    await user.type(screen.getByLabelText('Your message'), '<script>alert(1)</script>');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    await screen.findByText(/hi$/);
    expect(container.querySelector('img, script, b')).toBeNull();
  });

  it('blocks empty and oversized messages and shows the counter', async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    setup();
    const send = screen.getByRole('button', { name: 'Send' });
    expect(send).toBeDisabled();
    await user.type(screen.getByLabelText('Your message'), '   ');
    expect(send).toBeDisabled();
    await user.clear(screen.getByLabelText('Your message'));
    const input = screen.getByLabelText('Your message');
    await user.click(input);
    await user.paste('x'.repeat(MAX_CHARS + 1));
    expect(send).toBeDisabled();
    expect(input).toHaveAttribute('aria-invalid', 'true');
    expect(screen.getByText(`${MAX_CHARS + 1} of ${MAX_CHARS}`)).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it.each([
    [429, 'rate_limited', /sent many messages/],
    [409, 'session_full', /conversation is full/],
    [404, 'not_found', /couldn't find/],
    [503, 'unavailable', /unavailable right now/],
  ])('shows a clear message for %s and keeps what the learner typed', async (status, code, pattern) => {
    vi.stubGlobal('fetch', vi.fn(async () => ok({ code }, status)));
    const user = userEvent.setup();
    setup();
    await user.type(screen.getByLabelText('Your message'), 'my question');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(pattern);
    expect(screen.getByLabelText('Your message')).toHaveValue('my question');
    expect(screen.getByRole('button', { name: 'Send' })).toBeEnabled();
  });

  it('sends the learner to the login when the session expired', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ok({ code: 'unauthorized' }, 401)));
    const user = userEvent.setup();
    setup();
    await user.type(screen.getByLabelText('Your message'), 'hi');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    await screen.findByRole('alert');
    expect(push).toHaveBeenCalledWith('/login');
  });

  it('handles a network failure and ignores a second submit while sending', async () => {
    let resolve!: (r: Response) => void;
    const fetchMock = vi.fn(() => new Promise<Response>((r) => (resolve = r)));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    setup();
    await user.type(screen.getByLabelText('Your message'), 'hi');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    expect(screen.getByRole('button', { name: 'Thinking…' })).toBeDisabled();
    await user.click(screen.getByRole('button', { name: 'Give me a hint' }));
    expect(fetchMock).toHaveBeenCalledTimes(1);
    resolve(ok(reply()));
    await screen.findByText(/overloaded API server/);

    vi.stubGlobal('fetch', vi.fn(async () => { throw new Error('offline'); }));
    await user.type(screen.getByLabelText('Your message'), 'again');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(/unavailable right now/);
  });

  it('deletes the conversation and starts over', async () => {
    const fetchMock = vi.fn(async (_url: string, init?: RequestInit) => (init?.method === 'DELETE' ? new Response(null, { status: 204 }) : ok(reply())));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    setup();
    expect(screen.queryByRole('button', { name: 'Delete conversation' })).toBeNull();
    await user.type(screen.getByLabelText('Your message'), 'hi');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    await user.click(await screen.findByRole('button', { name: 'Delete conversation' }));
    expect(await screen.findByText('Conversation deleted.')).toBeInTheDocument();
    expect(fetchMock).toHaveBeenLastCalledWith('/api/mentor/sessions/sess-1', { method: 'DELETE' });
    expect(screen.getByText(/No messages yet/)).toBeInTheDocument();
    await user.type(screen.getByLabelText('Your message'), 'new');
    await user.click(screen.getByRole('button', { name: 'Send' }));
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(3));
    expect(JSON.parse((fetchMock.mock.calls[2] as unknown as [string, RequestInit])[1].body as string).session_id).toBeUndefined();
  });
});
