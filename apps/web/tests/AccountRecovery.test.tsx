import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { StrictMode } from 'react';
import { ForgotPasswordForm } from '@/components/ForgotPasswordForm';
import { ResetPasswordForm } from '@/components/ResetPasswordForm';
import { VerifyEmailBanner } from '@/components/VerifyEmailBanner';
import { VerifyEmailStatus } from '@/components/VerifyEmailStatus';
vi.mock('@/i18n/routing', async () => (await import('./routingMock')).routingMock);

import { mockFetch, renderWithIntl } from './helpers';

const bodyOf = (fn: { mock: { calls: unknown[][] } }) => JSON.parse(((fn.mock.calls[0] as unknown[])[1] as RequestInit).body as string);

describe('ForgotPasswordForm', () => {
  it('validates the address before calling the API', async () => {
    const fetchMock = mockFetch(202, { ok: true });
    renderWithIntl(<ForgotPasswordForm />);
    await userEvent.type(screen.getByLabelText('Email'), 'not-an-email');
    await userEvent.click(screen.getByRole('button', { name: 'Send reset link' }));
    expect(await screen.findByText('Enter a valid email address.')).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('shows the same neutral confirmation whatever the account situation', async () => {
    const fetchMock = mockFetch(202, { ok: true });
    renderWithIntl(<ForgotPasswordForm />);
    await userEvent.type(screen.getByLabelText('Email'), 'ana@example.com');
    await userEvent.click(screen.getByRole('button', { name: 'Send reset link' }));
    expect(await screen.findByRole('status')).toHaveTextContent('If an account exists for that email');
    expect(bodyOf(fetchMock)).toEqual({ email: 'ana@example.com' });
  });

  it('shows rate limiting and server errors as an alert', async () => {
    mockFetch(429, { code: 'rate_limited' });
    renderWithIntl(<ForgotPasswordForm />);
    await userEvent.type(screen.getByLabelText('Email'), 'ana@example.com');
    await userEvent.click(screen.getByRole('button', { name: 'Send reset link' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('Too many attempts');
  });
});

describe('ResetPasswordForm', () => {
  async function fill(password: string, confirm: string) {
    await userEvent.type(screen.getByLabelText('New password'), password);
    await userEvent.type(screen.getByLabelText('Repeat the new password'), confirm);
    await userEvent.click(screen.getByRole('button', { name: 'Save new password' }));
  }

  it('checks length and confirmation locally', async () => {
    const fetchMock = mockFetch(200, { ok: true });
    renderWithIntl(<ResetPasswordForm token={'t'.repeat(43)} />);
    await fill('short', 'different');
    expect(await screen.findByText('Use at least 8 characters.')).toBeInTheDocument();
    expect(screen.getByText('The passwords do not match.')).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('sends the token and the new password, then points to log in', async () => {
    const token = 'a'.repeat(43);
    const fetchMock = mockFetch(200, { ok: true });
    renderWithIntl(<ResetPasswordForm token={token} />);
    await fill('a-brand-new-pass', 'a-brand-new-pass');
    expect(await screen.findByRole('status')).toHaveTextContent('Your password was changed');
    expect(bodyOf(fetchMock)).toEqual({ token, new_password: 'a-brand-new-pass' });
    expect(screen.getByRole('link', { name: 'Log in' })).toBeInTheDocument();
  });

  it('explains an invalid or expired link', async () => {
    mockFetch(400, { code: 'invalid_token' });
    renderWithIntl(<ResetPasswordForm token={'b'.repeat(43)} />);
    await fill('a-brand-new-pass', 'a-brand-new-pass');
    expect(await screen.findByRole('alert')).toHaveTextContent('invalid or has expired');
  });
});

describe('VerifyEmailStatus', () => {
  it('confirms the address once, even if the effect runs twice', async () => {
    const fetchMock = mockFetch(200, { ok: true });
    // StrictMode runs effects twice, like the development server does.
    renderWithIntl(
      <StrictMode>
        <VerifyEmailStatus token={'c'.repeat(43)} />
      </StrictMode>,
    );
    expect(screen.getByRole('status')).toHaveTextContent('Confirming your email');
    expect(await screen.findByText('Your email is confirmed. Thank you!')).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(screen.getByRole('link', { name: 'Go to your dashboard' })).toBeInTheDocument();
  });

  it('reports an invalid link and an unreachable server differently', async () => {
    mockFetch(400, { code: 'invalid_token' });
    const first = renderWithIntl(<VerifyEmailStatus token={'d'.repeat(43)} />);
    expect(await screen.findByText(/invalid or has expired/)).toBeInTheDocument();
    first.unmount();
    mockFetch(503, { code: 'unavailable' });
    renderWithIntl(<VerifyEmailStatus token={'e'.repeat(43)} />);
    expect(await screen.findByText(/couldn't reach the server/)).toBeInTheDocument();
  });
});

describe('VerifyEmailBanner', () => {
  it('asks the server for a new link and confirms it', async () => {
    const fetchMock = mockFetch(202, { ok: true });
    renderWithIntl(<VerifyEmailBanner />);
    await userEvent.click(screen.getByRole('button', { name: 'Send the link again' }));
    expect(await screen.findByText('We sent a new link. Check your inbox.')).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith('/api/auth/resend-verification', expect.objectContaining({ method: 'POST' }));
  });

  it('tells the learner when sending is rate limited', async () => {
    mockFetch(429, { code: 'rate_limited' });
    renderWithIntl(<VerifyEmailBanner />);
    await userEvent.click(screen.getByRole('button', { name: 'Send the link again' }));
    await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent('Too many requests'));
  });
});
