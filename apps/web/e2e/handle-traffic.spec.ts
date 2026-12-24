import { expect, test } from '@playwright/test';
import {
  completeFirstMission, completeLesson, connect, LESSONS, newUser, openMission, registerInEnglish, saveDesign,
  selectNode, xpOnDashboard,
} from './helpers';

/** Mission 3: learn why one server is not enough, scale out behind a load balancer and prove it by simulating. */
test('a learner scales the app out behind a load balancer and completes Mission 3', async ({ page }) => {
  await registerInEnglish(page, newUser('scale'));

  // Mission 3 stays locked until Mission 2 is done.
  await page.goto('/en/missions');
  await page.getByRole('link', { name: /Handle the Traffic/ }).click();
  await expect(page.getByText('Locked ·')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled();

  await completeFirstMission(page);

  await openMission(page, 'Handle the Traffic');
  await expect(page.getByText('Available ·')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled();

  // Learn: scaling and load balancers.
  await completeLesson(page, LESSONS.scaling.title, LESSONS.scaling.answers);
  await completeLesson(page, LESSONS.loadBalancer.title, LESSONS.loadBalancer.answers);

  // Build: the guided start is one server and a big database.
  await openMission(page, 'Handle the Traffic');
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  const checklist = page.getByRole('heading', { name: 'Mission checklist' }).locator('..');
  await expect(checklist).toContainText('Add a load balancer to share the traffic.');
  const projectUrl = page.url();

  // Simulate the unchanged design first: one server cannot take the growing traffic.
  await page.goto(`${projectUrl}/simulate?scenario=growing-traffic`);
  await expect(page.getByRole('radio', { name: /Growing traffic/ })).toBeChecked();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system serves most requests but loses some.')).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Bottlenecks' })).toBeVisible();

  // Fix it: put a load balancer in front of two servers. The direct client -> server link must go,
  // otherwise part of the traffic would skip the balancer.
  await page.goto(projectUrl);
  await page.getByRole('button', { name: 'Add Load balancer' }).click();
  await page.getByRole('button', { name: 'Add API Server' }).click();
  await selectNode(page, 'browser_1');
  await page.getByRole('button', { name: 'Remove the connection Browser (browser_1) → API Server (api_server_1)' }).click();
  await connect(page, 'load_balancer_1');
  await selectNode(page, 'load_balancer_1');
  await connect(page, 'api_server_1');
  await connect(page, 'api_server_2');
  await selectNode(page, 'api_server_2');
  await connect(page, 'sql_database_1');

  const inWords = page.getByRole('region', { name: 'Architecture in words' });
  await expect(inWords).toContainText('Browser (browser_1) → Load balancer (load_balancer_1)');
  await expect(inWords).not.toContainText('Browser (browser_1) → API Server (api_server_1)');
  await expect(checklist.getByText('— Not done yet')).toHaveCount(0);
  await saveDesign(page);

  // Simulate again: healthy now.
  await page.getByRole('link', { name: 'Simulate' }).click();
  await page.getByRole('radio', { name: /Growing traffic/ }).check();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system handles this scenario.')).toBeVisible();

  // Complete the mission: XP once, and a second attempt adds nothing.
  const xpBefore = await xpOnDashboard(page);
  await openMission(page, 'Handle the Traffic');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned 200 XP\./)).toBeVisible();
  const xpAfterMission3 = await xpOnDashboard(page);
  expect(xpAfterMission3 - xpBefore).toBe(200);

  await openMission(page, 'Handle the Traffic');
  await expect(page.getByText('You already completed this mission.')).toBeVisible();
  expect(await xpOnDashboard(page)).toBe(xpAfterMission3);
});
