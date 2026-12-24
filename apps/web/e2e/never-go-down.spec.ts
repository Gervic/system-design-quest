import { expect, test } from '@playwright/test';
import {
  completeCachingMission, completeFirstMission, completeLesson, completeScalingMission, connect, LESSONS, newUser,
  openMission, registerInEnglish, saveDesign, selectNode, xpOnDashboard,
} from './helpers';

/** Mission 5: redundancy is not enough, the survivors need spare capacity (N+1). */
test('a learner adds spare capacity so the app survives a server failure and completes Mission 5', async ({ page }) => {
  await registerInEnglish(page, newUser('ha'));
  await completeFirstMission(page);
  await completeScalingMission(page);
  await completeCachingMission(page);

  await openMission(page, 'Never Go Down');
  await expect(page.getByText('Available ·')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled();

  await completeLesson(page, LESSONS.redundancy.title, LESSONS.redundancy.answers);
  await completeLesson(page, LESSONS.availability.title, LESSONS.availability.answers);

  // The guided start is already balanced and redundant: the checklist is complete, but is it enough?
  await openMission(page, 'Never Go Down');
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  const projectUrl = page.url();
  const checklist = page.getByRole('heading', { name: 'Mission checklist' }).locator('..');
  await expect(checklist).toContainText('Add a load balancer to share the traffic.');
  await expect(checklist.getByText('— Not done yet')).toHaveCount(0);

  // Peak traffic with one server down: the remaining server cannot carry everything.
  await page.goto(`${projectUrl}/simulate?scenario=peak-server-failure`);
  await expect(page.getByRole('radio', { name: /Peak traffic with a server down/ })).toBeChecked();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system serves most requests but loses some.')).toBeVisible();
  await expect(page.getByText(/Add more application servers behind the load balancer/)).toBeVisible();

  // Add a third server: after losing one, two are left to share the load.
  await page.goto(projectUrl);
  await page.getByRole('button', { name: 'Add API Server' }).click();
  await selectNode(page, 'load_balancer_1');
  await connect(page, 'api_server_3');
  await selectNode(page, 'api_server_3');
  await connect(page, 'sql_database_1');
  await saveDesign(page);

  await page.getByRole('link', { name: 'Simulate' }).click();
  await page.getByRole('radio', { name: /Peak traffic with a server down/ }).check();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system handles this scenario.')).toBeVisible();
  await expect(page.getByText('The failure was absorbed: other components kept serving requests.')).toBeVisible();

  const xpBefore = await xpOnDashboard(page);
  await openMission(page, 'Never Go Down');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned 220 XP\./)).toBeVisible();
  const xpAfter = await xpOnDashboard(page);
  expect(xpAfter - xpBefore).toBe(220);

  await openMission(page, 'Never Go Down');
  await expect(page.getByText('You already completed this mission.')).toBeVisible();
  expect(await xpOnDashboard(page)).toBe(xpAfter);
});
