import { expect, test } from '@playwright/test';
import { completeInternetMission, completeLesson, LESSONS, newUser, registerInEnglish, xpOnDashboard } from './helpers';

/**
 * Critical learner journey (CLAUDE.md 11.3): register -> locale -> lessons + quizzes -> build an
 * architecture -> simulate -> complete the mission and earn XP exactly once.
 */

test('a new learner completes the first mission and earns XP exactly once', async ({ page }) => {
  // 1-2. Register in English (language is an explicit preference).
  await registerInEnglish(page, newUser('e2e'));
  expect(await xpOnDashboard(page)).toBe(0);

  // Missions are played in order: Mission 2 is locked until Mission 1 is done.
  await page.goto('/en/missions');
  await page.getByRole('link', { name: /Build Your First App/ }).click();
  await expect(page.getByText('Locked ·')).toBeVisible();
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled();
  await completeInternetMission(page);

  // 3-4. The lesson of this mission and its quiz.
  await completeLesson(page, LESSONS.clientServerDatabase.title, LESSONS.clientServerDatabase.answers);
  const xpAfterLessons = await xpOnDashboard(page);
  expect(xpAfterLessons).toBeGreaterThan(0);

  // The mission is not completable yet: the architecture and the simulation are missing.
  await page.goto('/en/missions');
  await page.getByRole('link', { name: /Build Your First App/ }).click();
  await expect(page.getByRole('button', { name: 'Complete mission' })).toBeDisabled();

  // 5. Build: the guided start has a browser and an API server; add and connect a database.
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  await page.getByRole('button', { name: 'Add SQL database' }).click();
  await page.locator('.react-flow__node', { hasText: 'API Server' }).click();
  await page.getByLabel('Connect to').selectOption('sql_database_1');
  await page.getByRole('button', { name: 'Add connection' }).click();
  // The text alternative to the diagram lists the connections (accessibility requirement).
  const inWords = page.getByRole('region', { name: 'Architecture in words' });
  await expect(inWords).toContainText('Browser (browser_1) → API Server (api_server_1)');
  await expect(inWords).toContainText('API Server (api_server_1) → SQL database (sql_database_1)');
  await page.getByRole('button', { name: 'Save', exact: true }).click();
  await expect(page.getByText('All changes saved')).toBeVisible();

  // 6-7. Simulate normal traffic and review the feedback.
  await page.getByRole('link', { name: 'Simulate' }).click();
  await expect(page).toHaveURL(/\/simulate/);
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByRole('heading', { name: 'Result' })).toBeVisible();
  await expect(page.getByText('The system handles this scenario.')).toBeVisible();

  // 8. Complete the mission: XP is granted once, and repeating the action does not add more.
  await page.goto('/en/missions');
  await page.getByRole('link', { name: /Build Your First App/ }).click();
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned \d+ XP\./)).toBeVisible();
  const xpAfterMission = await xpOnDashboard(page);
  expect(xpAfterMission).toBeGreaterThan(xpAfterLessons);

  await page.goto('/en/missions');
  await page.getByRole('link', { name: /Build Your First App/ }).click();
  await expect(page.getByText('You already completed this mission.')).toBeVisible();
  expect(await xpOnDashboard(page)).toBe(xpAfterMission);
});
