import { expect, test, type Page } from '@playwright/test';

/**
 * Critical learner journey (CLAUDE.md 11.3): register -> locale -> lessons + quizzes -> build an
 * architecture -> simulate -> complete the mission and earn XP exactly once.
 */

const unique = Date.now().toString(36);
const user = {
  email: `e2e-${unique}@example.com`,
  username: `e2e_${unique}`,
  password: 'correct-horse-battery',
};

async function answerQuiz(page: Page, answers: Record<string, string>) {
  for (const [question, option] of Object.entries(answers)) {
    await page.getByRole('group', { name: question }).getByLabel(option, { exact: true }).check();
  }
  await page.getByRole('button', { name: 'Check answers' }).click();
  await expect(page.getByText(/Well done! You got 3 of 3 right\./)).toBeVisible();
}

async function completeLesson(page: Page, title: string, answers: Record<string, string>) {
  await page.goto('/en/learn');
  await page.getByRole('link', { name: title }).click();
  await expect(page.getByRole('heading', { level: 1, name: title })).toBeVisible();
  await answerQuiz(page, answers);
  await page.getByRole('button', { name: 'Mark lesson as complete' }).click();
  await expect(page.getByText(/You earned \d+ XP!/)).toBeVisible();
}

async function xpOnDashboard(page: Page): Promise<number> {
  await page.goto('/en/dashboard');
  const text = await page.getByText('Experience points').locator('..').innerText();
  return Number(/(\d+)/.exec(text.replace('Experience points', ''))?.[1]);
}

test('a new learner completes the first mission and earns XP exactly once', async ({ page }) => {
  // 1-2. Register in English (language is an explicit preference).
  await page.goto('/en/register');
  await page.getByLabel('Email').fill(user.email);
  await page.getByLabel('Username').fill(user.username);
  await page.getByLabel('Password').fill(user.password);
  await page.getByLabel('Preferred language').selectOption('en');
  await page.getByLabel('How much do you know about technology?').selectOption('beginner');
  await page.getByRole('button', { name: 'Create account' }).click();
  await expect(page).toHaveURL(/\/en\/dashboard/);
  expect(await xpOnDashboard(page)).toBe(0);

  // 3-4. Lessons and their quizzes.
  await completeLesson(page, 'Client, Server and Database', {
    'Which part of an app is the program the user directly interacts with?': 'Client',
    'Where does an app permanently keep information such as users and messages?': 'In the database',
    'A client usually talks to the database directly, without a server in between.': 'False',
  });
  await completeLesson(page, 'How a web request works (HTTP)', {
    'What does a server send back after receiving a request?': 'A response',
    'What does the status code 404 mean?': 'The page was not found',
    'HTTP is the set of rules clients and servers use to communicate on the web.': 'True',
  });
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
