import { expect, type Page } from '@playwright/test';

export const PASSWORD = 'correct-horse-battery';

export function newUser(prefix: string) {
  const unique = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
  return { email: `${prefix}-${unique}@example.com`, username: `${prefix}_${unique}`, password: PASSWORD };
}

export async function registerInEnglish(page: Page, user: ReturnType<typeof newUser>) {
  await page.goto('/en/register');
  await page.getByLabel('Email').fill(user.email);
  await page.getByLabel('Username').fill(user.username);
  await page.getByLabel('Password').fill(user.password);
  await page.getByLabel('Preferred language').selectOption('en');
  await page.getByLabel('How much do you know about technology?').selectOption('beginner');
  await page.getByRole('button', { name: 'Create account' }).click();
  await expect(page).toHaveURL(/\/en\/dashboard/);
}

export async function answerQuiz(page: Page, answers: Record<string, string>) {
  for (const [question, option] of Object.entries(answers)) {
    await page.getByRole('group', { name: question }).getByLabel(option, { exact: true }).check();
  }
  await page.getByRole('button', { name: 'Check answers' }).click();
  await expect(page.getByText(/Well done! You got 3 of 3 right\./)).toBeVisible();
}

export async function completeLesson(page: Page, title: string, answers: Record<string, string>) {
  await page.goto('/en/learn');
  await page.getByRole('link', { name: title }).click();
  await expect(page.getByRole('heading', { level: 1, name: title })).toBeVisible();
  await answerQuiz(page, answers);
  await page.getByRole('button', { name: 'Mark lesson as complete' }).click();
  await expect(page.getByText(/You earned \d+ XP!/)).toBeVisible();
}

export async function xpOnDashboard(page: Page): Promise<number> {
  await page.goto('/en/dashboard');
  const text = await page.getByText('Experience points').locator('..').innerText();
  return Number(/(\d+)/.exec(text.replace('Experience points', ''))?.[1]);
}

export const LESSONS = {
  clientServerDatabase: {
    title: 'Client, Server and Database',
    answers: {
      'Which part of an app is the program the user directly interacts with?': 'Client',
      'Where does an app permanently keep information such as users and messages?': 'In the database',
      'A client usually talks to the database directly, without a server in between.': 'False',
    },
  },
  http: {
    title: 'How a web request works (HTTP)',
    answers: {
      'What does a server send back after receiving a request?': 'A response',
      'What does the status code 404 mean?': 'The page was not found',
      'HTTP is the set of rules clients and servers use to communicate on the web.': 'True',
    },
  },
  scaling: {
    title: 'When more people arrive: scaling',
    answers: {
      'A server handles 1,000 requests per second and 1,500 arrive. What happens to the extra requests?': 'They are lost or delayed',
      'Which option is horizontal scaling?': 'Adding more servers that share the work',
      'With vertical scaling, one very powerful server removes the risk of the system stopping if that server fails.': 'False',
    },
  },
  loadBalancer: {
    title: 'Load balancers: sharing the work',
    answers: {
      'What does a load balancer do?': 'It distributes requests among several servers',
      'Where does a load balancer usually sit?': 'Between the clients and the servers',
      'Adding a load balancer and more servers always removes the database as a possible bottleneck.': 'False',
    },
  },
} as const;

export async function openMission(page: Page, title: string) {
  await page.goto('/en/missions');
  await page.getByRole('link', { name: new RegExp(title) }).click();
  await expect(page.getByRole('heading', { level: 1, name: title })).toBeVisible();
}

/** The learner clicks a component on the canvas to see (and edit) its properties. */
export async function selectNode(page: Page, id: string) {
  await page.locator(`.react-flow__node[data-id="${id}"]`).click();
  await expect(page.getByRole('region', { name: /^Properties:/ })).toBeVisible();
}

export async function connect(page: Page, targetId: string) {
  await page.getByLabel('Connect to').selectOption(targetId);
  await page.getByRole('button', { name: 'Add connection' }).click();
}

export async function saveDesign(page: Page) {
  await page.getByRole('button', { name: 'Save', exact: true }).click();
  await expect(page.getByText('All changes saved')).toBeVisible();
}

/** Mission 2 end to end: both lessons, the client-server-database design and a healthy simulation. */
export async function completeFirstMission(page: Page) {
  await completeLesson(page, LESSONS.clientServerDatabase.title, LESSONS.clientServerDatabase.answers);
  await completeLesson(page, LESSONS.http.title, LESSONS.http.answers);
  await openMission(page, 'Build Your First App');
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  await page.getByRole('button', { name: 'Add SQL database' }).click();
  await selectNode(page, 'api_server_1');
  await connect(page, 'sql_database_1');
  await saveDesign(page);
  await page.getByRole('link', { name: 'Simulate' }).click();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system handles this scenario.')).toBeVisible();
  await openMission(page, 'Build Your First App');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned \d+ XP\./)).toBeVisible();
}
