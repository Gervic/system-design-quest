import { expect, test } from '@playwright/test';
import {
  completeLesson, connect, LESSONS, newUser, openMission, registerInEnglish, saveDesign, selectNode, xpOnDashboard,
} from './helpers';

/** Mission 1: three lessons, then draw the route of a request. No simulation is needed. */
test('a learner draws the route through the internet and DNS and completes Mission 1', async ({ page }) => {
  await registerInEnglish(page, newUser('net'));

  // Missions are played in order: the next one stays locked until this one is done.
  await openMission(page, 'Build Your First App');
  await expect(page.getByText('Locked ·')).toBeVisible();

  await openMission(page, 'How the Internet Works');
  await expect(page.getByText('Available ·')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled();
  // This mission has no simulation step.
  await expect(page.getByText(/simulation/i)).toHaveCount(0);

  await completeLesson(page, LESSONS.internet.title, LESSONS.internet.answers);
  await completeLesson(page, LESSONS.dns.title, LESSONS.dns.answers);
  await completeLesson(page, LESSONS.http.title, LESSONS.http.answers);

  await openMission(page, 'How the Internet Works');
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled(); // still needs the route
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  const checklist = page.getByRole('heading', { name: 'Mission checklist' }).locator('..');
  await expect(checklist).toContainText('Add the internet between the client and the server.');

  // Draw the route: client -> internet -> DNS -> server.
  await page.getByRole('button', { name: 'Add Internet' }).click();
  await page.getByRole('button', { name: 'Add DNS' }).click();
  await selectNode(page, 'browser_1');
  await connect(page, 'internet_1');
  await selectNode(page, 'internet_1');
  await connect(page, 'dns_1');
  await selectNode(page, 'dns_1');
  await connect(page, 'server_1');

  const inWords = page.getByRole('region', { name: 'Architecture in words' });
  await expect(inWords).toContainText('Browser (browser_1) → Internet (internet_1)');
  await expect(inWords).toContainText('DNS (dns_1) → Server (server_1)');
  await expect(checklist.getByText('— Not done yet')).toHaveCount(0);
  await saveDesign(page);

  const xpBefore = await xpOnDashboard(page);
  await openMission(page, 'How the Internet Works');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned 100 XP\./)).toBeVisible();
  const xpAfter = await xpOnDashboard(page);
  expect(xpAfter - xpBefore).toBe(100);

  await openMission(page, 'How the Internet Works');
  await expect(page.getByText('You already completed this mission.')).toBeVisible();
  expect(await xpOnDashboard(page)).toBe(xpAfter);

  // Mission 2 is now open.
  await openMission(page, 'Build Your First App');
  await expect(page.getByText('Available ·')).toBeVisible();
});
