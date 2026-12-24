import { readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { expect } from '@playwright/test';

// Must match `outboxDir` in playwright.config.ts (the API writes its e-mails there in the e2e setup).
const OUTBOX = path.resolve(__dirname, '../../api/.e2e-outbox');

type Mail = { to: string; subject: string; body: string };

/** The newest e-mail to `to` whose subject matches, waiting for the API's background task to write it. */
export async function latestMail(to: string, subject: RegExp): Promise<Mail> {
  let found: Mail | undefined;
  await expect
    .poll(
      () => {
        let files: string[] = [];
        try {
          files = readdirSync(OUTBOX).sort();
        } catch {
          return false;
        }
        const mails = files.map((f) => JSON.parse(readFileSync(path.join(OUTBOX, f), 'utf8')) as Mail);
        found = mails.filter((m) => m.to === to && subject.test(m.subject)).pop();
        return found !== undefined;
      },
      { message: `waiting for an e-mail to ${to}` },
    )
    .toBe(true);
  return found as Mail;
}

/** The first link of the e-mail, rewritten to the locale-less path the test navigates to. */
export function linkIn(mail: Mail): string {
  const match = /https?:\/\/\S+/.exec(mail.body);
  expect(match, mail.body).not.toBeNull();
  return (match as RegExpExecArray)[0];
}
