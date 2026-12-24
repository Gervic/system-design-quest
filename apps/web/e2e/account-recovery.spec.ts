import { expect, test } from '@playwright/test';
import { linkIn, latestMail } from './mail';
import { newUser, registerInEnglish } from './helpers';

test('a learner confirms the email through the link in the message', async ({ page }) => {
  const user = newUser('verify');
  await registerInEnglish(page, user);
  await expect(page.getByRole('region', { name: 'Confirm your email' })).toBeVisible();

  const mail = await latestMail(user.email, /Confirm your email/);
  await page.goto(linkIn(mail));
  await expect(page.getByText('Your email is confirmed. Thank you!')).toBeVisible();

  await page.getByRole('link', { name: 'Go to your dashboard' }).click();
  await expect(page).toHaveURL(/\/en\/dashboard/);
  await expect(page.getByRole('region', { name: 'Confirm your email' })).toHaveCount(0);

  // The link works only once.
  await page.goto(linkIn(mail));
  await expect(page.getByText(/invalid or has expired/)).toBeVisible();
});

test('a learner who forgot the password resets it and the old password stops working', async ({ page, context }) => {
  const user = newUser('reset');
  await registerInEnglish(page, user);
  await page.getByRole('button', { name: 'Log out' }).click();

  await page.goto('/en/login');
  await page.getByRole('link', { name: 'Forgot your password?' }).click();
  await expect(page.getByRole('heading', { name: 'Forgot your password?' })).toBeVisible();
  await page.getByLabel('Email').fill(user.email);
  await page.getByRole('button', { name: 'Send reset link' }).click();
  await expect(page.getByRole('status').filter({ hasText: 'If an account exists' })).toBeVisible();

  const mail = await latestMail(user.email, /Reset your System Design Quest password/);
  await page.goto(linkIn(mail));
  await page.getByLabel('New password', { exact: true }).fill('a-brand-new-pass-1');
  await page.getByLabel('Repeat the new password').fill('a-brand-new-pass-1');
  await page.getByRole('button', { name: 'Save new password' }).click();
  await expect(page.getByText(/Your password was changed/)).toBeVisible();

  await context.clearCookies();
  await page.goto('/en/login');
  await page.getByLabel('Email').fill(user.email);
  await page.getByLabel('Password').fill(user.password);
  await page.getByRole('button', { name: 'Log in' }).click();
  await expect(page.getByRole('alert').filter({ hasText: 'Incorrect email or password' })).toBeVisible();

  await page.getByLabel('Password').fill('a-brand-new-pass-1');
  await page.getByRole('button', { name: 'Log in' }).click();
  await expect(page).toHaveURL(/\/en\/dashboard/);
});

test('asking for a reset link never reveals whether the address has an account', async ({ page }) => {
  await page.goto('/en/forgot-password');
  await page.getByLabel('Email').fill(`nobody-${Date.now()}@example.com`);
  await page.getByRole('button', { name: 'Send reset link' }).click();
  await expect(page.getByRole('status').filter({ hasText: 'If an account exists' })).toBeVisible();
});
