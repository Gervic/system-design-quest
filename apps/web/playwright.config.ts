import path from 'node:path';
import { defineConfig, devices } from '@playwright/test';

/**
 * End-to-end tests run against the real stack: FastAPI (fresh SQLite database, migrated and
 * seeded) + the production build of the Next.js app. AI providers are never called: the mentor is
 * rule based and content generation is not part of the learner journey.
 *
 *   E2E_PYTHON  Python with apps/api requirements installed (default: python3)
 */
const WEB_PORT = 3100;
const API_PORT = 8100;
const apiDir = path.resolve(__dirname, '../api');
const dbFile = path.join(apiDir, '.e2e.sqlite3');
const python = process.env.E2E_PYTHON ?? 'python3';
// Account e-mails are written here as JSON files instead of being sent (see e2e/mail.ts).
export const outboxDir = path.join(apiDir, '.e2e-outbox');

export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  timeout: 90_000,
  expect: { timeout: 10_000 },
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  use: {
    baseURL: `http://localhost:${WEB_PORT}`,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: [
    {
      // A new database every run keeps the journey independent of earlier data.
      command: `rm -rf ${dbFile} ${outboxDir} && ${python} -c "from app.core.init_db import init_database; init_database()" && ${python} -m uvicorn app.main:app --port ${API_PORT}`,
      cwd: apiDir,
      env: {
        DATABASE_URL: `sqlite:///${dbFile}`,
        SECRET_KEY: 'e2e-only-secret',
        // Every test registers from the same address, so the per-address limits are raised for this run only.
        AUTH_REGISTER_MAX_PER_IP: '1000',
        AUTH_LOGIN_MAX_ATTEMPTS_PER_IP: '1000',
        AUTH_FORGOT_MAX_PER_IP: '1000',
        // Tokens that start inside the renewal window, so the middleware renews the session on every request.
        ACCESS_TOKEN_EXPIRE_MINUTES: '10',
        AUTH_REFRESH_MAX_PER_USER: '100000',
        EMAIL_PROVIDER: 'file',
        EMAIL_OUTBOX_DIR: outboxDir,
        APP_BASE_URL: `http://localhost:${WEB_PORT}`,
      },
      url: `http://localhost:${API_PORT}/health`,
      reuseExistingServer: false,
      timeout: 120_000,
    },
    {
      command: `npm run build && npx next start -p ${WEB_PORT}`,
      env: { API_URL: `http://localhost:${API_PORT}` },
      url: `http://localhost:${WEB_PORT}/en`,
      reuseExistingServer: false,
      timeout: 300_000,
    },
  ],
});
