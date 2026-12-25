import logging
from datetime import datetime
from typing import Dict, List, Optional

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.models import (
    ContentVersion,
    Lesson,
    LessonProgress,
    Module,
    Profile,
    Quiz,
    QuizAttempt,
    QuizAttemptAnswer,
    QuizQuestion,
    Track,
    User,
)
from app.core.utils import generate_id
from app.modules.gamification.service import (
    XP_LESSON_COMPLETED,
    XP_QUIZ_PASSED,
    career_summary,
    evaluate_achievements,
    grant_xp,
)
from app.modules.learning import schemas

logger = logging.getLogger(__name__)

FALLBACK_LANGUAGE = "en"
PASS_THRESHOLD = 0.6  # fraction of correct answers needed to pass a quiz


class NotFoundError(Exception):
    pass


class InvalidAnswersError(Exception):
    pass


class ContentUnavailableError(Exception):
    pass


def _language(user: User, requested: Optional[str] = None) -> str:
    """The language of the content to show: the one the learner is browsing in (when the request names a supported
    one), else the profile preference, else English."""
    if requested:
        return requested
    return user.profile.language if user.profile and user.profile.language else FALLBACK_LANGUAGE


def _latest_published(versions: List[ContentVersion], language: str) -> Optional[ContentVersion]:
    """Latest published version in `language`, falling back to English."""
    for lang in (language, FALLBACK_LANGUAGE):
        candidates = [v for v in versions if v.language == lang and v.is_published]
        if candidates:
            return max(candidates, key=lambda v: v.version or 0)
    return None


def _status(progress: Optional[LessonProgress]) -> str:
    return progress.status if progress and progress.status else "not_started"


def list_tracks(db: Session, user: User, requested_language: Optional[str] = None) -> List[schemas.TrackOut]:
    language = _language(user, requested_language)
    progress = {p.lesson_id: p for p in db.query(LessonProgress).filter_by(user_id=user.id)}
    tracks = db.query(Track).filter(Track.is_active.is_(True)).order_by(Track.order).all()
    out = []
    for track in tracks:
        modules = []
        for module in sorted((m for m in track.modules if m.is_active), key=lambda m: m.order or 0):
            lessons = []
            for lesson in sorted((l for l in module.lessons if l.is_active), key=lambda l: l.order or 0):
                version = _latest_published(lesson.content, language)
                if version is None:
                    continue  # nothing published yet: do not show an empty lesson
                lessons.append(
                    schemas.LessonSummary(
                        id=lesson.id,
                        slug=lesson.slug,
                        title=version.title or lesson.title,
                        status=_status(progress.get(lesson.id)),
                    )
                )
            modules.append(
                schemas.ModuleOut(
                    id=module.id, slug=module.slug, name=module.name,
                    description=module.description, lessons=lessons,
                )
            )
        out.append(
            schemas.TrackOut(
                id=track.id, slug=track.slug, name=track.name,
                description=track.description, modules=modules,
            )
        )
    return out


def _active_lesson(db: Session, lesson_id: str) -> Lesson:
    lesson = db.get(Lesson, lesson_id)
    if lesson is None or not lesson.is_active:
        raise NotFoundError
    return lesson


def _quiz_for(lesson: Lesson, language: str) -> Optional[Quiz]:
    for lang in (language, FALLBACK_LANGUAGE):
        quizzes = sorted((q for q in lesson.quizzes if q.language == lang), key=lambda q: q.order or 0)
        if quizzes:
            return quizzes[0]
    return None


def get_lesson(db: Session, user: User, lesson_id: str, requested_language: Optional[str] = None) -> schemas.LessonOut:
    lesson = _active_lesson(db, lesson_id)
    language = _language(user, requested_language)
    version = _latest_published(lesson.content, language)
    if version is None:
        raise NotFoundError
    try:
        content = schemas.LessonContent.model_validate(version.content)
    except ValidationError:
        # Persisted content is untrusted until validated.
        logger.error("Invalid content for lesson %s version %s", lesson.id, version.id)
        raise ContentUnavailableError
    progress = db.query(LessonProgress).filter_by(user_id=user.id, lesson_id=lesson.id).first()
    quiz = _quiz_for(lesson, language)
    return schemas.LessonOut(
        id=lesson.id,
        slug=lesson.slug,
        title=version.title or lesson.title,
        language=version.language,
        content=content,
        status=_status(progress),
        quiz=schemas.QuizSummary(id=quiz.id, title=quiz.title) if quiz else None,
    )


def complete_lesson(db: Session, user: User, lesson_id: str) -> schemas.LessonCompleteOut:
    lesson = _active_lesson(db, lesson_id)
    # Completing does not depend on the language the learner read it in: any published version counts.
    if not any(v.is_published for v in lesson.content):
        raise NotFoundError
    progress = db.query(LessonProgress).filter_by(user_id=user.id, lesson_id=lesson.id).first()
    if progress is None:
        try:
            with db.begin_nested():
                progress = LessonProgress(id=generate_id(), user_id=user.id, lesson_id=lesson.id)
                db.add(progress)
                db.flush()
        except IntegrityError:  # concurrent request created it first
            progress = db.query(LessonProgress).filter_by(user_id=user.id, lesson_id=lesson.id).one()
    if progress.status != "completed":
        progress.status = "completed"
        progress.completed_at = datetime.utcnow()
    # Idempotent regardless of the status flag: the XP event's unique key is the guard.
    awarded = grant_xp(
        db, user.id, "lesson_completed", lesson.id, XP_LESSON_COMPLETED, f"Completed lesson {lesson.slug}"
    )
    evaluate_achievements(db, user.id)
    db.commit()
    total = db.query(Profile.total_xp).filter(Profile.user_id == user.id).scalar() or 0
    return schemas.LessonCompleteOut(
        status="completed", xp_awarded=XP_LESSON_COMPLETED if awarded else 0, total_xp=total
    )


def get_quiz(db: Session, user: User, quiz_id: str) -> schemas.QuizOut:
    quiz = db.get(Quiz, quiz_id)
    if quiz is None or not quiz.lesson.is_active:
        raise NotFoundError
    questions = sorted(quiz.questions, key=lambda q: q.order or 0)
    return schemas.QuizOut(
        id=quiz.id,
        title=quiz.title,
        lesson_id=quiz.lesson_id,
        questions=[
            schemas.QuestionOut(id=q.id, text=q.question_text, type=q.question_type or "multiple_choice",
                                options=list(q.options or []))
            for q in questions
        ],
    )


def _validate_answers(questions: List[QuizQuestion], answers: Dict[str, str]) -> Dict[str, int]:
    """Answers must cover exactly the quiz's questions, each a valid option index."""
    if set(answers) != {q.id for q in questions}:
        raise InvalidAnswersError("Answer every question of this quiz, and only those")
    parsed: Dict[str, int] = {}
    for q in questions:
        raw = answers[q.id]
        if not raw.isdigit() or int(raw) >= len(q.options or []):
            raise InvalidAnswersError("Invalid option selected")
        parsed[q.id] = int(raw)
    return parsed


def submit_attempt(db: Session, user: User, quiz_id: str, payload: schemas.AttemptIn) -> schemas.AttemptOut:
    quiz = db.get(Quiz, quiz_id)
    if quiz is None or not quiz.lesson.is_active:
        raise NotFoundError
    questions = sorted(quiz.questions, key=lambda q: q.order or 0)
    chosen = _validate_answers(questions, payload.answers)

    results = []
    attempt = QuizAttempt(id=generate_id(), quiz_id=quiz.id, user_id=user.id, completed_at=datetime.utcnow())
    for q in questions:
        correct_option = int(q.correct_answer)
        is_correct = chosen[q.id] == correct_option
        results.append(
            schemas.QuestionResult(
                question_id=q.id, correct=is_correct, correct_option=correct_option, explanation=q.explanation
            )
        )
        attempt.answers.append(
            QuizAttemptAnswer(id=generate_id(), question_id=q.id, user_answer=str(chosen[q.id]), is_correct=is_correct)
        )
    score = sum(r.correct for r in results) / len(results) if results else 0.0
    attempt.score = score
    attempt.passed = bool(results) and score >= PASS_THRESHOLD
    db.add(attempt)

    awarded = False
    if attempt.passed:
        awarded = grant_xp(db, user.id, "quiz_passed", quiz.id, XP_QUIZ_PASSED, f"Passed quiz {quiz.title or quiz.id}")
    evaluate_achievements(db, user.id)
    db.commit()
    total = db.query(Profile.total_xp).filter(Profile.user_id == user.id).scalar() or 0
    return schemas.AttemptOut(
        id=attempt.id, score=score, passed=attempt.passed, xp_awarded=XP_QUIZ_PASSED if awarded else 0,
        total_xp=total, completed_at=attempt.completed_at, results=results,
    )


def completed_lesson_slugs(db: Session, user_id: str) -> set:
    """Public helper for other modules: slugs of the lessons this user has completed."""
    rows = (
        db.query(Lesson.slug).join(LessonProgress, LessonProgress.lesson_id == Lesson.id)
        .filter(LessonProgress.user_id == user_id, LessonProgress.status == "completed")
    )
    return {r[0] for r in rows}


def get_progress(db: Session, user: User) -> schemas.ProgressOut:
    completed = [
        p.lesson_id for p in db.query(LessonProgress).filter_by(user_id=user.id, status="completed")
    ]
    passed_quizzes = [
        row[0] for row in db.query(QuizAttempt.quiz_id).filter_by(user_id=user.id, passed=True).distinct()
    ]
    total_lessons = (
        db.query(Lesson).join(Module).filter(Lesson.is_active.is_(True), Module.is_active.is_(True)).count()
    )
    profile = user.profile
    total_xp = (profile.total_xp or 0) if profile else 0
    return schemas.ProgressOut(
        total_xp=total_xp,
        current_career_level=career_summary(total_xp)["career_level"],
        **{k: v for k, v in career_summary(total_xp).items() if k != "career_level"},
        lessons_completed=len(completed),
        lessons_total=total_lessons,
        completed_lesson_ids=completed,
        passed_quiz_ids=passed_quizzes,
    )


class PublishConflictError(Exception):
    """Content cannot be published as asked. `code` is a stable, machine-readable reason."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def publish_lesson_content(
    db: Session, *, module_slug: str, lesson_slug: str, language: str, title: str, content: dict, quiz: dict,
    order: Optional[int] = None, generation_model: Optional[str] = None, generation_prompt_hash: Optional[str] = None,
) -> str:
    """Public helper for the content workflow: publishes already validated content as a lesson (or as a new
    language of an existing lesson in the same module) with its quiz. Returns the lesson id. The caller commits.

    `content` is checked against the LessonContent contract here, so nothing that fails it can reach learners.
    """
    try:
        validated = schemas.LessonContent.model_validate(content)
    except ValidationError:
        raise PublishConflictError("invalid_content")
    module = db.query(Module).filter_by(slug=module_slug).first()
    if module is None:
        raise PublishConflictError("module_not_found")

    lesson = db.query(Lesson).filter_by(slug=lesson_slug).first()
    if lesson is None:
        next_order = (max((l.order or 0 for l in module.lessons), default=0)) + 1
        lesson = Lesson(id=generate_id(), module_id=module.id, title=title, slug=lesson_slug, order=order or next_order, is_active=True)
        db.add(lesson)
        db.flush()
    else:
        if lesson.module_id != module.id:
            raise PublishConflictError("slug_in_other_module")
        has_content = db.query(ContentVersion).filter_by(lesson_id=lesson.id, language=language).first() is not None
        has_quiz = db.query(Quiz).filter_by(lesson_id=lesson.id, language=language).first() is not None
        if has_content or has_quiz:
            raise PublishConflictError("language_exists")  # never overwrite published content

    now = datetime.utcnow()
    db.add(ContentVersion(
        id=generate_id(), lesson_id=lesson.id, version=1, language=language, title=title,
        content=validated.model_dump(), generation_model=generation_model, generation_prompt_hash=generation_prompt_hash,
        is_published=True, published_at=now,
    ))
    quiz_row = Quiz(id=generate_id(), lesson_id=lesson.id, title=quiz["title"], language=language, order=1)
    db.add(quiz_row)
    db.flush()
    for i, q in enumerate(quiz["questions"], 1):
        db.add(QuizQuestion(
            id=generate_id(), quiz_id=quiz_row.id, question_text=q["text"], question_type=q["type"], options=q["options"],
            correct_answer=str(q["correct_index"]), explanation=q["explanation"], order=i,
        ))
    db.flush()
    return lesson.id
