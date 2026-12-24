import { getTranslations, setRequestLocale } from 'next-intl/server';
import { CompleteLessonButton } from '@/components/CompleteLessonButton';
import { LessonContent } from '@/components/LessonContent';
import { QuizForm } from '@/components/QuizForm';
import { Link } from '@/i18n/routing';
import { getLesson, getQuiz } from '@/lib/api/learning';

export const dynamic = 'force-dynamic';

export default async function LessonPage({ params: { locale, id } }: { params: { locale: string; id: string } }) {
  setRequestLocale(locale);
  const lesson = await getLesson(id, locale);
  const [quiz, t] = await Promise.all([
    lesson.quiz ? getQuiz(lesson.quiz.id, locale) : Promise.resolve(null),
    getTranslations('learn'),
  ]);
  const { learning_objectives: objectives, blocks } = lesson.content;

  return (
    <article className="space-y-8">
      <Link href="/learn" className="text-sm font-medium text-brand underline">
        <span aria-hidden="true">← </span>
        {t('backToLessons')}
      </Link>
      <header className="space-y-3">
        <h1 className="text-3xl font-bold">{lesson.title}</h1>
        {objectives.length > 0 && (
          <section aria-labelledby="objectives" className="rounded-md bg-white p-4 shadow-sm">
            <h2 id="objectives" className="font-semibold">
              {t('objectives')}
            </h2>
            <ul className="list-disc pl-6">
              {objectives.map((o) => (
                <li key={o}>{o}</li>
              ))}
            </ul>
          </section>
        )}
      </header>
      <LessonContent blocks={blocks} />
      <section aria-labelledby="quiz-title" className="space-y-4 border-t border-slate-300 pt-6">
        <h2 id="quiz-title" className="text-xl font-semibold">
          {t('quiz.title')}
        </h2>
        {quiz && quiz.questions.length > 0 ? <QuizForm quiz={quiz} /> : <p>{t('quiz.noQuiz')}</p>}
      </section>
      <CompleteLessonButton lessonId={lesson.id} completed={lesson.status === 'completed'} />
    </article>
  );
}
