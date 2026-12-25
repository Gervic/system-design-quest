'use client';

import { useLocale, useTranslations } from 'next-intl';
import { useRef, useState } from 'react';
import { FormAlert } from '@/components/FormAlert';
import { useRouter } from '@/i18n/routing';
import { deleteMentorSession, sendMentorMessage, type MentorError } from '@/lib/mentor/client';
import type { MentorReply } from '@/lib/mentor/types';

export const MAX_CHARS = 1000;
const KIND_ICON: Record<MentorReply['kind'], string> = { socratic: '?', hint: '💡', boundary: 'ℹ', fallback: '⚠' };

type Entry = { id: number; role: 'user'; text: string } | { id: number; role: 'mentor'; reply: MentorReply };

/** Turns a grounding code (e.g. `simulation_outcome:failing`) into a localized fact. Unknown codes are dropped.
 *  Mission codes are handled by the caller because their names live in the `missions` catalog. */
function useGrounded() {
  const t = useTranslations('mentor');
  return (code: string): string | null => {
    const [key, ...rest] = code.split(':');
    const value = rest.join(':');
    if (!value || !t.has(`grounded.${key}`)) return null;
    const lookup: Record<string, string> = {
      focus: `focus.${value}`, level: `levelName.${value}`, simulation_outcome: `outcome.${value}`,
      issue: `issueName.${value}`, intent: `intentName.${value}`,
    };
    const path = lookup[key];
    return path && t.has(path) ? t(`grounded.${key}`, { value: t(path) }) : null;
  };
}

function MentorBubble({ reply }: { reply: MentorReply }) {
  const t = useTranslations('mentor');
  const tm = useTranslations('missions');
  const ground = useGrounded();
  const facts = reply.grounded_on
    .map((c) => {
      if (c.startsWith('mission:')) {
        const slug = c.slice('mission:'.length);
        return tm.has(`items.${slug}.title`) ? t('grounded.mission', { value: tm(`items.${slug}.title`) }) : null;
      }
      return ground(c);
    })
    .filter((f): f is string => f !== null);
  return (
    <div className="rounded-md border border-indigo-200 bg-indigo-50 p-3">
      <p className="text-sm font-semibold">
        <span aria-hidden="true">{KIND_ICON[reply.kind]} </span>
        {t(`kind.${reply.kind}`)}
        {reply.kind === 'hint' && reply.hint_level > 0 && <span className="font-normal"> · {t('hintLevel', { n: reply.hint_level })}</span>}
      </p>
      <p className="mt-1">{reply.text}</p>
      {reply.questions.length > 0 && (
        <div className="mt-2">
          <p className="text-sm font-semibold">{t('questionsTitle')}</p>
          <ul className="list-disc space-y-1 pl-5">
            {reply.questions.map((q) => (
              <li key={q}>{q}</li>
            ))}
          </ul>
        </div>
      )}
      {facts.length > 0 && (
        <details className="mt-2 text-sm">
          <summary className="cursor-pointer font-medium">{t('groundedTitle')}</summary>
          <p className="mt-1 text-slate-700">{t('groundedHint')}</p>
          <ul className="list-disc pl-5">
            {facts.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </details>
      )}
    </div>
  );
}

export function MentorPanel({ architectureId, missionId }: { architectureId: string; missionId: string | null }) {
  const t = useTranslations('mentor');
  const locale = useLocale();
  const router = useRouter();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [text, setText] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<MentorError | null>(null);
  const [notice, setNotice] = useState('');
  const [deleting, setDeleting] = useState(false);
  const counter = useRef(0);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  async function send(message: string) {
    const clean = message.trim();
    if (!clean || sending) return;
    setSending(true);
    setError(null);
    setNotice('');
    const result = await sendMentorMessage({
      message: clean, session_id: sessionId, mission_id: missionId, architecture_id: architectureId,
      language: locale === 'pt-BR' ? 'pt-BR' : 'en',
    });
    setSending(false);
    if (!result.ok) {
      if (result.code === 'unauthorized') router.push('/login');
      setError(result.code);
      return; // the typed text is kept so nothing is lost
    }
    setSessionId(result.data.session_id);
    setEntries((prev) => [
      ...prev,
      { id: ++counter.current, role: 'user', text: clean },
      { id: ++counter.current, role: 'mentor', reply: result.data.reply },
    ]);
    setText('');
    inputRef.current?.focus();
  }

  async function onDelete() {
    if (!sessionId || deleting) return;
    setDeleting(true);
    const ok = await deleteMentorSession(sessionId);
    setDeleting(false);
    if (!ok) {
      setNotice(t('deleteError'));
      return;
    }
    setEntries([]);
    setSessionId(undefined);
    setError(null);
    setNotice(t('deleted'));
  }

  const over = text.length > MAX_CHARS;
  return (
    <section aria-labelledby="mentor-title" className="space-y-3 rounded-md border border-slate-300 p-4">
      <div>
        <h2 id="mentor-title" className="text-xl font-semibold">
          {t('title')}
        </h2>
        <p className="text-sm text-slate-700">{t('intro')}</p>
        <p className="text-sm font-medium text-slate-800">{t('disclaimer')}</p>
      </div>

      <div role="log" aria-live="polite" aria-label={t('log')} className="max-h-96 space-y-3 overflow-y-auto">
        {entries.length === 0 && <p className="text-sm text-slate-700">{t('empty')}</p>}
        {entries.map((e) =>
          e.role === 'user' ? (
            <div key={e.id} className="rounded-md bg-slate-100 p-3">
              <p className="text-sm font-semibold">{t('you')}</p>
              <p className="whitespace-pre-wrap break-words">{e.text}</p>
            </div>
          ) : (
            <div key={e.id}>
              <p className="sr-only">{t('mentor')}</p>
              <MentorBubble reply={e.reply} />
            </div>
          ),
        )}
      </div>

      <FormAlert message={error ? t(`errors.${error}`) : undefined} />
      <p role="status" className="text-sm">{sending ? t('sending') : notice}</p>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!over) void send(text);
        }}
        className="space-y-2"
      >
        <label htmlFor="mentor-input" className="block font-medium">{t('inputLabel')}</label>
        <textarea
          ref={inputRef}
          id="mentor-input"
          rows={3}
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={sending}
          aria-invalid={over}
          aria-describedby="mentor-hint mentor-count"
          className="w-full rounded-md border border-slate-400 p-2 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
        />
        <p id="mentor-hint" className="text-sm text-slate-700">{t('inputHint', { max: MAX_CHARS })}</p>
        <p id="mentor-count" className={`text-sm ${over ? 'font-semibold text-red-800' : 'text-slate-700'}`}>
          {over && <span aria-hidden="true">⚠ </span>}
          {t('count', { n: text.length, max: MAX_CHARS })}
        </p>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="submit"
            disabled={sending || text.trim() === '' || over}
            className="rounded-md bg-brand px-4 py-2 font-semibold text-white hover:bg-brand-dark focus:outline-none focus-visible:ring-2 focus-visible:ring-brand focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {sending ? t('sending') : t('send')}
          </button>
          <button
            type="button"
            disabled={sending}
            onClick={() => void send(t('hintMessage'))}
            className="rounded-md border border-brand px-4 py-2 font-semibold text-brand hover:bg-indigo-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:cursor-not-allowed disabled:opacity-60"
          >
            {t('hintButton')}
          </button>
          <button
            type="button"
            disabled={sending}
            onClick={() => void send(t('answerMessage'))}
            className="rounded-md border border-slate-400 px-4 py-2 font-medium hover:bg-slate-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:cursor-not-allowed disabled:opacity-60"
          >
            {t('answerButton')}
          </button>
          {sessionId && (
            <button
              type="button"
              disabled={deleting || sending}
              onClick={onDelete}
              className="ml-auto text-sm font-medium text-red-800 underline focus:outline-none focus-visible:ring-2 focus-visible:ring-brand disabled:opacity-60"
            >
              {deleting ? t('deleting') : t('delete')}
            </button>
          )}
        </div>
      </form>
    </section>
  );
}
