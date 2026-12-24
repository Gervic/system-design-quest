import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { LoginForm } from '@/components/LoginForm';
vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { mockFetch, push, renderWithIntl } from './helpers';

async function fill(email: string, password: string) {
  const user = userEvent.setup();
  if (email) await user.type(screen.getByLabelText('Email'), email);
  if (password) await user.type(screen.getByLabelText('Password'), password);
  await user.click(screen.getByRole('button', { name: 'Log in' }));
}

describe('LoginForm', () => {
  beforeEach(() => push.mockClear());

  it('shows field errors and does not call the API when invalid', async () => {
    const fetchMock = mockFetch(200, { ok: true });
    renderWithIntl(<LoginForm />);
    await fill('not-an-email', '');
    expect(await screen.findByText('Enter a valid email address.')).toBeInTheDocument();
    expect(screen.getByText('Enter your password.')).toBeInTheDocument();
    expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true');
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('redirects to the dashboard on success', async () => {
    const fetchMock = mockFetch(200, { ok: true });
    renderWithIntl(<LoginForm />);
    await fill('ana@example.com', 'secret-pass');
    await waitFor(() => expect(push).toHaveBeenCalledWith('/dashboard'));
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/auth/login',
      expect.objectContaining({ body: JSON.stringify({ email: 'ana@example.com', password: 'secret-pass' }) }),
    );
  });

  it('shows an accessible alert on invalid credentials', async () => {
    mockFetch(401, { code: 'invalid_credentials' });
    renderWithIntl(<LoginForm />);
    await fill('ana@example.com', 'wrong-pass');
    expect(await screen.findByRole('alert')).toHaveTextContent('Incorrect email or password.');
    expect(push).not.toHaveBeenCalled();
    expect(screen.getByRole('button', { name: 'Log in' })).toBeEnabled();
  });

  it('tells the learner to wait when there were too many attempts', async () => {
    mockFetch(429, { code: 'rate_limited' });
    renderWithIntl(<LoginForm />);
    await fill('ana@example.com', 'wrong-pass');
    expect(await screen.findByRole('alert')).toHaveTextContent('Too many attempts. Please wait a few minutes');
    expect(push).not.toHaveBeenCalled();
    expect(screen.getByRole('button', { name: 'Log in' })).toBeEnabled();
  });

  it('shows a retryable message when the server is unreachable', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('network')));
    renderWithIntl(<LoginForm />);
    await fill('ana@example.com', 'secret-pass');
    expect(await screen.findByRole('alert')).toHaveTextContent(/couldn't reach the server/i);
  });

  it('renders in pt-BR', () => {
    renderWithIntl(<LoginForm />, 'pt-BR');
    expect(screen.getByLabelText('E-mail')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Entrar' })).toBeInTheDocument();
  });

  it('prevents duplicate submissions while pending', async () => {
    let resolve!: (r: Response) => void;
    const fetchMock = vi.fn().mockReturnValue(new Promise<Response>((r) => (resolve = r)));
    vi.stubGlobal('fetch', fetchMock);
    renderWithIntl(<LoginForm />);
    await fill('ana@example.com', 'secret-pass');
    const button = await screen.findByRole('button', { name: 'Logging in…' });
    expect(button).toBeDisabled();
    resolve(new Response('{}', { status: 200 }));
    await waitFor(() => expect(push).toHaveBeenCalled());
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });
});
