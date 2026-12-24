import { expect, test } from '@playwright/test';
import {
  completeFirstMission, completeLesson, completeScalingMission, connect, LESSONS, newUser, openMission,
  registerInEnglish, saveDesign, selectNode, xpOnDashboard,
} from './helpers';

/** Mission 4: find the database bottleneck in a scaled-out app and take work off it with a cache. */
test('a learner removes the database bottleneck with a cache and completes Mission 4', async ({ page }) => {
  await registerInEnglish(page, newUser('cache'));
  await completeFirstMission(page);
  await completeScalingMission(page);

  await openMission(page, 'Make It Faster');
  await expect(page.getByText('Available ·')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled();

  await completeLesson(page, LESSONS.latency.title, LESSONS.latency.answers);
  await completeLesson(page, LESSONS.caching.title, LESSONS.caching.answers);

  // The guided start is the scaled-out app with a small database.
  await openMission(page, 'Make It Faster');
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  const projectUrl = page.url();
  const checklist = page.getByRole('heading', { name: 'Mission checklist' }).locator('..');
  await expect(checklist).toContainText('Add a cache to keep popular answers close to the application.');

  // Simulate the unchanged design: the database cannot answer so many queries.
  await page.goto(`${projectUrl}/simulate?scenario=popular-pages`);
  await expect(page.getByRole('radio', { name: /Popular pages/ })).toBeChecked();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system loses most requests in this scenario.')).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Bottlenecks' })).toBeVisible();
  await expect(page.getByText(/Add a cache in front of/)).toBeVisible();

  // Fix it: both servers ask a cache first.
  await page.goto(projectUrl);
  await page.getByRole('button', { name: 'Add Cache' }).click();
  await selectNode(page, 'api_server_1');
  await connect(page, 'cache_1');
  await selectNode(page, 'api_server_2');
  await connect(page, 'cache_1');
  await expect(checklist.getByText('— Not done yet')).toHaveCount(0);
  await saveDesign(page);

  await page.getByRole('link', { name: 'Simulate' }).click();
  await page.getByRole('radio', { name: /Popular pages/ }).check();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system handles this scenario.')).toBeVisible();

  const xpBefore = await xpOnDashboard(page);
  await openMission(page, 'Make It Faster');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned 180 XP\./)).toBeVisible();
  const xpAfter = await xpOnDashboard(page);
  expect(xpAfter - xpBefore).toBe(180);

  await openMission(page, 'Make It Faster');
  await expect(page.getByText('You already completed this mission.')).toBeVisible();
  expect(await xpOnDashboard(page)).toBe(xpAfter);
});
