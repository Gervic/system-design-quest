const push = vi.fn();
vi.mock('@/i18n/routing', async () => {
  const mod = await import('./routingMock');
  return { ...mod.routingMock, useRouter: () => ({ push, refresh: vi.fn(), replace: vi.fn() }) };
});

import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { DraftReview } from '@/components/admin/DraftReview';
import { GenerateForm, validateGeneration } from '@/components/admin/GenerateForm';
import { LessonEditor, toLesson } from '@/components/admin/LessonEditor';
import { draft, lesson } from './adminFixtures';
import { renderWithIntl } from './helpers';

const ok = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const modules = [{ slug: 'applications', name: 'Applications' }, { slug: 'internet', name: 'Internet' }];
const body = (fn: { mock: { calls: unknown[][] } }, n = 0) => JSON.parse(((fn.mock.calls[n] as unknown[])[1] as RequestInit).body as string);

beforeEach(() => push.mockClear());

describe('validateGeneration', () => {
  const base = { topic: 'load-balancing', level: 'beginner' as const, language: 'en' as const, content_types: ['text' as const], learning_objectives: ['Explain a thing'], approved_sources: [] };
  it('accepts a valid request', () => expect(validateGeneration(base)).toBeNull());
  it.each([
    [{ topic: 'Load Balancing' }, 'topic'], [{ topic: 'x' }, 'topic'],
    [{ learning_objectives: ['no'] }, 'objectives'], [{ learning_objectives: ['<b>bold</b> objective'] }, 'objectives'],
    [{ approved_sources: [{ id: 'bad id', title: 't' }] }, 'sources'], [{ approved_sources: [{ id: 'a', title: '' }] }, 'sources'],
    [{ approved_sources: [{ id: 'a', title: 't', url: 'http://x.example' }] }, 'sources'],
  ])('rejects %j', (over, expected) => expect(validateGeneration({ ...base, ...over })).toBe(expected));
});

describe('GenerateForm', () => {
  it('validates before calling the API and keeps the form usable', async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<GenerateForm />);
    await user.type(screen.getByLabelText('Topic'), 'Bad Topic');
    await user.type(screen.getByLabelText('Objective 1'), 'Explain a thing');
    await user.click(screen.getByRole('button', { name: 'Generate draft' }));
    expect(screen.getByLabelText('Topic')).toHaveAttribute('aria-invalid', 'true');
    expect(screen.getByText(/lowercase letters, numbers, hyphens or underscores\./)).toBeInTheDocument();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it('sends exactly the request and opens the new draft', async () => {
    const fetchMock = vi.fn(async () => ok(draft({ id: 'new-1' }), 201));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<GenerateForm />, 'pt-BR');
    expect(screen.getByLabelText('Idioma')).toHaveValue('pt-BR');
    await user.type(screen.getByLabelText('Tópico'), 'load-balancing');
    await user.selectOptions(screen.getByLabelText('Nível'), 'advanced');
    await user.type(screen.getByLabelText('Objetivo 1'), 'Explicar o que um balanceador faz');
    await user.click(screen.getByRole('button', { name: /Adicionar objetivo/ }));
    await user.type(screen.getByLabelText('Objetivo 2'), 'Entender por que usar vários servidores');
    await user.click(screen.getByRole('button', { name: /Adicionar fonte/ }));
    await user.type(screen.getByLabelText('Id da fonte'), 'src1');
    await user.type(screen.getByLabelText('Título da fonte'), 'Guia interno');
    await user.click(screen.getByLabelText('Desafio'));
    await user.click(screen.getByRole('button', { name: 'Gerar rascunho' }));
    await waitFor(() => expect(push).toHaveBeenCalledWith('/admin/content/new-1'));
    const [url] = fetchMock.mock.calls[0] as unknown as [string];
    expect(url).toBe('/api/admin/content/generate');
    expect(body(fetchMock)).toEqual({
      topic: 'load-balancing', level: 'advanced', language: 'pt-BR',
      learning_objectives: ['Explicar o que um balanceador faz', 'Entender por que usar vários servidores'],
      content_types: ['text', 'analogy', 'quiz', 'challenge'], approved_sources: [{ id: 'src1', title: 'Guia interno' }],
    });
  });

  it.each([[429, 'rate_limited', /hourly limit/], [403, 'forbidden', /permission/], [503, 'unavailable', /unavailable right now/], [422, 'invalid', /couldn't accept/]])(
    'shows a clear message for %s',
    async (status, code, pattern) => {
      vi.stubGlobal('fetch', vi.fn(async () => ok({ code }, status)));
      const user = userEvent.setup();
      renderWithIntl(<GenerateForm />);
      await user.type(screen.getByLabelText('Topic'), 'load-balancing');
      await user.type(screen.getByLabelText('Objective 1'), 'Explain a thing');
      await user.click(screen.getByRole('button', { name: 'Generate draft' }));
      expect(await screen.findByRole('alert')).toHaveTextContent(pattern);
      expect(push).not.toHaveBeenCalled();
      expect(screen.getByRole('button', { name: 'Generate draft' })).toBeEnabled();
    },
  );

  it('prevents a second submit while generating', async () => {
    let resolve!: (r: Response) => void;
    const fetchMock = vi.fn(() => new Promise<Response>((r) => (resolve = r)));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<GenerateForm />);
    await user.type(screen.getByLabelText('Topic'), 'load-balancing');
    await user.type(screen.getByLabelText('Objective 1'), 'Explain a thing');
    await user.click(screen.getByRole('button', { name: 'Generate draft' }));
    expect(screen.getByRole('button', { name: /Generating/ })).toBeDisabled();
    await user.keyboard('{Enter}');
    expect(fetchMock).toHaveBeenCalledTimes(1);
    resolve(ok(draft(), 201));
    await waitFor(() => expect(push).toHaveBeenCalled());
  });
});

describe('DraftReview', () => {
  it('explains an invalid draft with localized, text-only issues and blocks nothing silently', () => {
    const d = draft({
      status: 'invalid', content: lesson(),
      issues: [{ code: 'disallowed_markup', severity: 'error', path: 'blocks.1.text' }, { code: 'missing_analogy', severity: 'warning', path: 'blocks' }, { code: 'brand_new_code', severity: 'warning', path: null }],
      raw_output: '<script>alert(1)</script> {"half": ',
    });
    const { container } = renderWithIntl(<DraftReview initial={d} modules={modules} />);
    expect(screen.getByText('Needs fixes', { selector: 'span' })).toBeInTheDocument();
    expect(screen.getByText(/Contains markup characters/)).toBeInTheDocument();
    expect(screen.getByText('Where: blocks.1.text')).toBeInTheDocument();
    expect(screen.getByText(/An analogy was requested/)).toBeInTheDocument();
    expect(screen.getByText('brand_new_code')).toBeInTheDocument(); // unknown codes still show
    expect(screen.queryByRole('button', { name: 'Approve' })).toBeNull(); // not approvable
    expect(container.querySelector('script')).toBeNull();
    expect(screen.getByText(/half/)).toBeInTheDocument();
  });

  it('shows why a generation failed', () => {
    renderWithIntl(<DraftReview initial={draft({ status: 'failed', content: null, error_code: 'refusal', title: null })} modules={modules} />);
    expect(screen.getByText('The AI model declined to write this content.')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Edit draft' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Approve' })).toBeNull();
  });

  it('previews the lesson as text with the correct answers marked, and lists the provenance', () => {
    const d = draft({ content: lesson({ blocks: [{ type: 'paragraph', text: '<img src=x onerror=alert(1)>hi' }, ...lesson().blocks] }) });
    const { container } = renderWithIntl(<DraftReview initial={d} modules={modules} />);
    expect(container.querySelector('img')).toBeNull();
    expect(screen.getAllByText(/\(Correct answer\)/)).toHaveLength(2);
    expect(screen.getByText('Internal primer')).toBeInTheDocument(); // cited source shown by title
    expect(screen.getByText('lesson-gen-1')).toBeInTheDocument();
    expect(screen.getByText('aaaaaaaaaaaa')).toBeInTheDocument();
  });

  it('approves, then publishes with the chosen module and slug, and links to the lesson', async () => {
    const fetchMock = vi.fn(async (url: string) => {
      if (url.endsWith('/approve')) return ok(draft({ status: 'approved' }));
      return ok({ status: 'published', lesson_id: 'lesson-9' });
    });
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<DraftReview initial={draft()} modules={modules} />);
    expect(screen.queryByText('Publish lesson')).toBeNull(); // publishing needs an approval first
    await user.click(screen.getByRole('button', { name: 'Approve' }));
    expect(await screen.findByText(/Draft approved\./)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Publish lesson' }));
    expect(await screen.findByText(/Choose a module\./)).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(1);
    await user.selectOptions(screen.getByLabelText('Module'), 'applications');
    await user.clear(screen.getByLabelText('Lesson slug'));
    await user.type(screen.getByLabelText('Lesson slug'), 'Bad Slug');
    await user.click(screen.getByRole('button', { name: 'Publish lesson' }));
    expect(await screen.findByText(/Use 2 to 100 characters/)).toBeInTheDocument();
    await user.clear(screen.getByLabelText('Lesson slug'));
    await user.type(screen.getByLabelText('Lesson slug'), 'load-balancing');
    await user.type(screen.getByLabelText('Position in the module (optional)'), '3');
    await user.click(screen.getByRole('button', { name: 'Publish lesson' }));
    expect(await screen.findByText(/Published! Learners can now open this lesson\./)).toBeInTheDocument();
    expect(body(fetchMock, 1)).toEqual({ module_slug: 'applications', lesson_slug: 'load-balancing', order: 3 });
    expect(screen.getByRole('link', { name: 'Open the lesson' })).toHaveAttribute('href', '/learn/lessons/lesson-9');
    expect(screen.queryByRole('button', { name: 'Reject' })).toBeNull();
  });

  it.each([
    ['has_errors', /still has errors/], ['language_exists', /never overwritten/], ['slug_in_other_module', /another module/], ['not_approved', /Approve the draft/],
  ])('maps the workflow error %s to a clear message and leaves the draft unchanged', async (code, pattern) => {
    vi.stubGlobal('fetch', vi.fn(async () => ok({ code }, 409)));
    const user = userEvent.setup();
    renderWithIntl(<DraftReview initial={draft()} modules={modules} />);
    await user.click(screen.getByRole('button', { name: 'Approve' }));
    expect(await screen.findByRole('alert')).toHaveTextContent(pattern);
    expect(screen.getByText('Ready for review', { selector: 'span' })).toBeInTheDocument();
  });

  it('rejects a draft and hides the actions that no longer apply', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ok(draft({ status: 'rejected' }))));
    const user = userEvent.setup();
    renderWithIntl(<DraftReview initial={draft()} modules={modules} />);
    await user.click(screen.getByRole('button', { name: 'Reject' }));
    expect(await screen.findByText(/Draft rejected\./)).toBeInTheDocument();
    for (const name of ['Approve', 'Reject', 'Edit draft']) expect(screen.queryByRole('button', { name })).toBeNull();
  });

  it('edits the draft, saves it and shows the re-run checks', async () => {
    const saved = draft({ title: 'Edited', content: lesson({ title: 'Edited' }), issues: [{ code: 'missing_analogy', severity: 'warning', path: 'blocks' }] });
    const fetchMock = vi.fn(async () => ok(saved));
    vi.stubGlobal('fetch', fetchMock);
    const user = userEvent.setup();
    renderWithIntl(<DraftReview initial={draft()} modules={modules} />);
    await user.click(screen.getByRole('button', { name: 'Edit draft' }));
    const title = screen.getByLabelText('Title');
    await user.clear(title);
    await user.type(title, 'Edited');
    await user.click(screen.getByRole('button', { name: 'Save changes' }));
    expect(await screen.findByText(/Changes saved\./)).toBeInTheDocument();
    const [url, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe('/api/admin/content/drafts/draft-1');
    expect(init.method).toBe('PUT');
    const sent = JSON.parse(init.body as string);
    expect(Object.keys(sent)).toEqual(['content']);
    expect(sent.content.title).toBe('Edited');
    expect(JSON.stringify(sent)).not.toContain('uid');
    expect(screen.getByText(/An analogy was requested/)).toBeInTheDocument();
    expect(screen.queryByLabelText('Title')).toBeNull(); // back to the preview
  });

  it('sends an expired session to the login', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ok({ code: 'unauthorized' }, 401)));
    const user = userEvent.setup();
    renderWithIntl(<DraftReview initial={draft()} modules={modules} />);
    await user.click(screen.getByRole('button', { name: 'Approve' }));
    await screen.findByRole('alert');
    expect(push).toHaveBeenCalledWith('/login');
  });
});

describe('LessonEditor', () => {
  const setup = (onSave = vi.fn()) => {
    renderWithIntl(<LessonEditor lesson={lesson()} sources={[{ id: 'src1', title: 'Internal primer' }]} saving={false} onSave={onSave} onCancel={vi.fn()} />);
    return onSave;
  };

  it('round-trips the lesson without editor-only fields', async () => {
    const onSave = setup();
    await userEvent.setup().click(screen.getByRole('button', { name: 'Save changes' }));
    expect(onSave).toHaveBeenCalledWith(lesson());
  });

  it('reorders, adds and removes blocks', async () => {
    const onSave = setup();
    const user = userEvent.setup();
    await user.click(screen.getByRole('button', { name: 'Move block 1 down' }));
    await user.selectOptions(screen.getByLabelText('Type of block to add'), 'list');
    await user.click(screen.getByRole('button', { name: /Add block/ }));
    await user.type(screen.getByLabelText('Items (one per line)'), 'one{Enter}two{Enter}{Enter}');
    await user.click(screen.getByRole('button', { name: 'Remove block 4' }));
    await user.click(screen.getByRole('button', { name: 'Save changes' }));
    const saved = onSave.mock.calls[0][0];
    expect(saved.blocks.map((b: { type: string }) => b.type)).toEqual(['paragraph', 'heading', 'glossary', 'list']);
    expect(saved.blocks[3].items).toEqual(['one', 'two']); // blank lines dropped
    expect(screen.queryByRole('button', { name: 'Move block 1 up' })).toBeDisabled();
  });

  it('keeps a true/false question at two options and moves the correct answer with removals', async () => {
    const onSave = setup();
    const user = userEvent.setup();
    const mc = screen.getByRole('group', { name: 'Question 1' });
    await user.click(within(mc).getByLabelText('Option 3 is the correct answer'));
    await user.click(within(mc).getByRole('button', { name: 'Remove option 1' }));
    await user.selectOptions(within(mc).getByLabelText('Question type'), 'true_false');
    expect(within(mc).getAllByRole('radio')).toHaveLength(2);
    expect(within(mc).queryByRole('button', { name: /Add option/ })).toBeNull();
    await user.click(screen.getByRole('button', { name: 'Save changes' }));
    const q = onSave.mock.calls[0][0].quiz.questions[0];
    expect(q.type).toBe('true_false');
    expect(q.options).toHaveLength(2);
    expect(q.correct_index).toBeLessThan(2);
  });

  it('toggles cited sources and objectives', async () => {
    const onSave = setup();
    const user = userEvent.setup();
    await user.click(screen.getByRole('checkbox', { name: 'Internal primer' }));
    await user.click(screen.getByRole('button', { name: /Add objective/ }));
    await user.type(screen.getByLabelText('Objective 2'), 'Another goal');
    await user.click(screen.getByRole('button', { name: 'Save changes' }));
    const saved = onSave.mock.calls[0][0];
    expect(saved.references).toEqual([]);
    expect(saved.learning_objectives).toEqual(['Explain what a load balancer does', 'Another goal']);
  });

  it('toLesson trims text', () => {
    const out = toLesson({ title: '  T  ', objectives: [{ uid: 1, text: ' o ' }, { uid: 2, text: '  ' }], blocks: [], quizTitle: ' Q ', questions: [], references: [] });
    expect(out.title).toBe('T');
    expect(out.learning_objectives).toEqual(['o']);
    expect(out.quiz.title).toBe('Q');
  });
});
