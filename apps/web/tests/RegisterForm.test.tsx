import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { RegisterForm } from '@/components/RegisterForm';
vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { mockFetch, push, renderWithIntl } from './helpers';

async function fillValid(overrides: { password?: string } = {}) {
  const user = userEvent.setup();
  await user.type(screen.getByLabelText('Email'), 'ana@example.com');
  await user.type(screen.getByLabelText('Username'), 'ana');
  await user.type(screen.getByLabelText('Password'), overrides.password ?? 'secret-pass');
  await user.click(screen.getByRole('button', { name: 'Create account' }));
  return user;
}

describe('RegisterForm', () => {
  beforeEach(() => push.mockClear());

  it('validates fields before calling the API', async () => {
    const fetchMock = mockFetch(201, { ok: true });
    renderWithIntl(<RegisterForm />);
    await fillValid({ password: 'short' });
    expect(await screen.findByText('Use at least 8 characters.')).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('defaults the language to the current locale and sends the payload', async () => {
    const fetchMock = mockFetch(201, { ok: true });
    renderWithIntl(<RegisterForm />, 'pt-BR');
    const user = userEvent.setup();
    await user.type(screen.getByLabelText('E-mail'), 'ana@example.com');
    await user.type(screen.getByLabelText('Nome de usuário'), 'ana');
    await user.type(screen.getByLabelText('Senha'), 'secret-pass');
    await user.click(screen.getByRole('button', { name: 'Criar conta' }));
    await waitFor(() => expect(push).toHaveBeenCalledWith('/dashboard'));
    const body = JSON.parse(fetchMock.mock.calls[0][1].body);
    expect(body).toEqual({
      email: 'ana@example.com',
      username: 'ana',
      password: 'secret-pass',
      language: 'pt-BR',
      initial_knowledge_level: 'beginner',
    });
  });

  it('shows a field error when the email is taken', async () => {
    mockFetch(409, { code: 'email_taken' });
    renderWithIntl(<RegisterForm />);
    await fillValid();
    expect(await screen.findByText('This email is already registered.')).toBeInTheDocument();
    expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true');
    expect(push).not.toHaveBeenCalled();
  });

  it('shows a field error when the username is taken', async () => {
    mockFetch(409, { code: 'username_taken' });
    renderWithIntl(<RegisterForm />);
    await fillValid();
    expect(await screen.findByText('This username is already taken.')).toBeInTheDocument();
  });

  it('associates hints with their inputs', () => {
    renderWithIntl(<RegisterForm />);
    const password = screen.getByLabelText('Password');
    expect(password).toHaveAccessibleDescription('At least 8 characters.');
  });
});
