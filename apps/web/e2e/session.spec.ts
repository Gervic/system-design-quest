import { expect, test } from '@playwright/test';
import { newUser, registerInEnglish } from './helpers';

test('logging out revokes the session token, not just the cookie', async ({ page, context }) => {
  await registerInEnglish(page, newUser('sess'));
  const [session] = (await context.cookies()).filter((c) => c.name === 'sdq_token');
  expect(session).toBeDefined();

  await page.getByRole('button', { name: 'Log out' }).click();
  await expect(page).toHaveURL(/\/en(\/login)?$|\/en\/login/);

  // Replaying the copied cookie (as a stolen token would be) no longer opens the dashboard.
  await context.addCookies([session]);
  await page.goto('/en/dashboard');
  await expect(page).toHaveURL(/\/en\/login/);
});

test('signing up with an existing email does not reveal that it is registered', async ({ page, context }) => {
  const user = newUser('dupe');
  await registerInEnglish(page, user);
  await context.clearCookies();

  await page.goto('/en/register');
  await page.getByLabel('Email').fill(user.email);
  await page.getByLabel('Username').fill(`${user.username}_2`);
  await page.getByLabel('Password').fill('a-different-password-1');
  await page.getByRole('button', { name: 'Create account' }).click();

  const alert = page.getByRole('alert').filter({ hasText: 'these details' });
  await expect(alert).toContainText("couldn't create an account with these details");
  await expect(alert).not.toContainText(/already registered/i);
  await expect(page).toHaveURL(/\/en\/register/);
});
