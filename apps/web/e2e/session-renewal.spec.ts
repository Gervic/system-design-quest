import { expect, test } from '@playwright/test';
import { newUser, registerInEnglish } from './helpers';

// The e2e API issues 10-minute tokens, which is inside the renewal window, so any page load renews the session.

test('an active session is renewed by the middleware and the renewed token works', async ({ page, context }) => {
  await registerInEnglish(page, newUser('renew'));
  const tokenOf = async () => (await context.cookies()).find((c) => c.name === 'sdq_token')?.value;
  const before = await tokenOf();
  expect(before).toBeTruthy();

  // Tokens carry second-resolution timestamps: wait so the renewed one differs from the first.
  await page.waitForTimeout(1100);
  await page.goto('/en/dashboard');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  const after = await tokenOf();
  expect(after).toBeTruthy();
  expect(after).not.toBe(before);

  // The renewed token is a full session: private pages and API routes accept it.
  await page.goto('/en/missions');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
});

test('logging out also stops the renewed token from working', async ({ page, context }) => {
  await registerInEnglish(page, newUser('renewout'));
  await page.waitForTimeout(1100);
  await page.goto('/en/dashboard');
  const renewed = (await context.cookies()).find((c) => c.name === 'sdq_token');
  expect(renewed).toBeDefined();

  await page.getByRole('button', { name: 'Log out' }).click();
  await expect(page).toHaveURL(/\/en(\/login)?$|\/en\/login/);

  await context.addCookies([renewed as NonNullable<typeof renewed>]);
  await page.goto('/en/dashboard');
  await expect(page).toHaveURL(/\/en\/login/);
});
