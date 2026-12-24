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
  latency: {
    title: 'Why is it slow? Latency and bottlenecks',
    answers: {
      'What is a bottleneck?': 'The component that limits the whole system',
      'Two servers handle 2,000 requests per second, but the database answers only 500 queries per second and each request needs one query. Roughly how many requests per second can the system serve?': 'About 500',
      'Adding more application servers always makes the whole system faster.': 'False',
    },
  },
  caching: {
    title: 'Caching: answering faster with a shortcut',
    answers: {
      'What does a cache hit mean?': 'The answer was found in the cache, without asking the database',
      '1,500 requests per second arrive and the cache has a hit ratio of 0.8. How many requests per second reach the database?': '300',
      'Cached data is always identical to what is in the database.': 'False',
    },
  },
  redundancy: {
    title: 'When something breaks: redundancy and failover',
    answers: {
      'What is a single point of failure?': 'A component that takes the whole system down if it fails',
      'What is failover?': 'Moving the work from a failed component to a healthy one',
      'Running the application on a single, very powerful server removes the single point of failure.': 'False',
    },
  },
  availability: {
    title: 'Staying up: availability and spare capacity',
    answers: {
      '1,500 requests per second arrive and each server handles 1,000. Two servers share the work. One fails. What happens?': 'The remaining server loses about 500 requests per second',
      'What does N+1 mean?': 'Planning one more component than the load needs',
      'Adding a second server is always enough to survive the failure of one server.': 'False',
    },
  },
  internet: {
    title: 'What is the internet?',
    answers: {
      'What is the internet?': 'A worldwide network of connected networks',
      'What is a packet?': 'A small piece of a message',
      'The web and the internet are exactly the same thing.': 'False',
    },
  },
  dns: {
    title: 'Addresses and names: IP and DNS',
    answers: {
      'What does DNS do?': 'Turns a domain name into an IP address',
      'What is an IP address?': 'A number that identifies a computer on a network',
      'The browser contacts the server first and asks DNS only afterwards.': 'False',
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

/** Mission 1 end to end: three lessons and the route client -> internet -> DNS -> server. No simulation. */
export async function completeInternetMission(page: Page) {
  await completeLesson(page, LESSONS.internet.title, LESSONS.internet.answers);
  await completeLesson(page, LESSONS.dns.title, LESSONS.dns.answers);
  await completeLesson(page, LESSONS.http.title, LESSONS.http.answers);
  await openMission(page, 'How the Internet Works');
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  await page.getByRole('button', { name: 'Add Internet' }).click();
  await page.getByRole('button', { name: 'Add DNS' }).click();
  await selectNode(page, 'browser_1');
  await connect(page, 'internet_1');
  await selectNode(page, 'internet_1');
  await connect(page, 'dns_1');
  await selectNode(page, 'dns_1');
  await connect(page, 'server_1');
  await saveDesign(page);
  await openMission(page, 'How the Internet Works');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned \d+ XP\./)).toBeVisible();
}

/** Missions 1 and 2 end to end (missions are played in order): the second one needs a healthy simulation. */
export async function completeFirstMission(page: Page) {
  await completeInternetMission(page);
  await completeLesson(page, LESSONS.clientServerDatabase.title, LESSONS.clientServerDatabase.answers);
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

/** Mission 3 end to end (needs Mission 2 done): lessons, a load balancer in front of two servers, a healthy run. */
export async function completeScalingMission(page: Page) {
  await completeLesson(page, LESSONS.scaling.title, LESSONS.scaling.answers);
  await completeLesson(page, LESSONS.loadBalancer.title, LESSONS.loadBalancer.answers);
  await openMission(page, 'Handle the Traffic');
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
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
  await saveDesign(page);
  await page.getByRole('link', { name: 'Simulate' }).click();
  await page.getByRole('radio', { name: /Growing traffic/ }).check();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system handles this scenario.')).toBeVisible();
  await openMission(page, 'Handle the Traffic');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned \d+ XP\./)).toBeVisible();
}

/** Mission 4 end to end (needs Mission 3 done): lessons, a cache used by both servers, a healthy run. */
export async function completeCachingMission(page: Page) {
  await completeLesson(page, LESSONS.latency.title, LESSONS.latency.answers);
  await completeLesson(page, LESSONS.caching.title, LESSONS.caching.answers);
  await openMission(page, 'Make It Faster');
  await page.getByRole('button', { name: 'Build your architecture' }).click();
  await expect(page).toHaveURL(/\/en\/builder\/[\w-]+/);
  await page.getByRole('button', { name: 'Add Cache' }).click();
  await selectNode(page, 'api_server_1');
  await connect(page, 'cache_1');
  await selectNode(page, 'api_server_2');
  await connect(page, 'cache_1');
  await saveDesign(page);
  await page.getByRole('link', { name: 'Simulate' }).click();
  await page.getByRole('radio', { name: /Popular pages/ }).check();
  await page.getByRole('button', { name: 'Run simulation' }).click();
  await expect(page.getByText('The system handles this scenario.')).toBeVisible();
  await openMission(page, 'Make It Faster');
  await page.getByRole('button', { name: 'Complete mission' }).click();
  await expect(page.getByText(/Mission completed! You earned \d+ XP\./)).toBeVisible();
}
