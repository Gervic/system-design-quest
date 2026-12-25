import pytest

from app.core.seed_content import LESSONS
from app.core.models import ContentVersion, Lesson, Profile, Quiz, XPEvent
from tests.conftest import make_user

API = "/api/v1"


def _lessons(client, headers):
    tracks = client.get(f"{API}/tracks", headers=headers).json()
    return [l for t in tracks for m in t["modules"] for l in m["lessons"]]


def _first_lesson(client, headers, slug="client-server-database"):
    return next(l for l in _lessons(client, headers) if l["slug"] == slug)


def _quiz_for(client, headers, lesson_id):
    quiz_id = client.get(f"{API}/lessons/{lesson_id}", headers=headers).json()["quiz"]["id"]
    return client.get(f"{API}/quizzes/{quiz_id}", headers=headers).json()


def _correct_answers(db, quiz):
    from app.core.models import QuizQuestion

    keys = {q.id: q.correct_answer for q in db.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz["id"])}
    return {q["id"]: keys[q["id"]] for q in quiz["questions"]}


def _wrong_answers(db, quiz):
    from app.core.models import QuizQuestion

    out = {}
    for q in db.query(QuizQuestion).filter(QuizQuestion.quiz_id == quiz["id"]):
        out[q.id] = str((int(q.correct_answer) + 1) % len(q.options))
    return out


def test_endpoints_require_auth(client, seeded):
    for path in ("/tracks", "/profile/progress", "/lessons/x", "/quizzes/x"):
        assert client.get(f"{API}{path}").status_code == 401
    assert client.post(f"{API}/lessons/x/complete").status_code == 401
    assert client.post(f"{API}/quizzes/x/attempts", json={"answers": {}}).status_code == 401


def test_tracks_are_localized_with_status(client, seeded):
    en = make_user(client, "ana", "en")
    pt = make_user(client, "bia", "pt-BR")
    assert {l["title"] for l in _lessons(client, en)} == {spec["content"]["en"]["title"] for spec in LESSONS}
    assert "Cliente, Servidor e Banco de Dados" in {l["title"] for l in _lessons(client, pt)}
    assert all(l["status"] == "not_started" for l in _lessons(client, en))


def test_lesson_content_is_validated_and_localized(client, seeded):
    headers = make_user(client, "bia", "pt-BR")
    lesson = _first_lesson(client, headers)
    body = client.get(f"{API}/lessons/{lesson['id']}", headers=headers).json()
    assert body["language"] == "pt-BR"
    assert body["content"]["schema_version"] == 1
    assert {b["type"] for b in body["content"]["blocks"]} >= {"heading", "glossary", "callout", "list"}
    assert body["quiz"]["id"]


def test_lesson_falls_back_to_english_when_translation_missing(client, seeded):
    headers = make_user(client, "bia", "pt-BR")
    lesson = _first_lesson(client, headers)
    seeded.query(ContentVersion).filter_by(lesson_id=lesson["id"], language="pt-BR").delete()
    seeded.commit()
    body = client.get(f"{API}/lessons/{lesson['id']}", headers=headers).json()
    assert body["language"] == "en"


def test_unpublished_or_unknown_lesson_is_404(client, seeded):
    headers = make_user(client)
    lesson = _first_lesson(client, headers)
    seeded.query(ContentVersion).filter_by(lesson_id=lesson["id"]).update({"is_published": False})
    seeded.commit()
    assert client.get(f"{API}/lessons/{lesson['id']}", headers=headers).status_code == 404
    assert client.post(f"{API}/lessons/{lesson['id']}/complete", headers=headers).status_code == 404
    assert client.get(f"{API}/lessons/nope", headers=headers).status_code == 404


def test_invalid_persisted_content_returns_generic_500(client, seeded):
    headers = make_user(client)
    lesson = _first_lesson(client, headers)
    seeded.query(ContentVersion).filter_by(lesson_id=lesson["id"]).update(
        {"content": {"schema_version": 1, "blocks": [{"type": "script", "text": "<script>"}]}}
    )
    seeded.commit()
    r = client.get(f"{API}/lessons/{lesson['id']}", headers=headers)
    assert r.status_code == 500
    assert "script" not in r.text


def test_complete_lesson_grants_xp_exactly_once(client, seeded):
    headers = make_user(client)
    lesson = _first_lesson(client, headers)
    first = client.post(f"{API}/lessons/{lesson['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/lessons/{lesson['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], first["total_xp"]) == (20, 20)
    assert (again["xp_awarded"], again["total_xp"]) == (0, 20)
    assert seeded.query(XPEvent).count() == 1
    assert _first_lesson(client, headers)["status"] == "completed"
    assert seeded.query(Profile).one().total_xp == 20


def test_quiz_payload_never_exposes_the_answer_key(client, seeded):
    headers = make_user(client)
    quiz = _quiz_for(client, headers, _first_lesson(client, headers)["id"])
    assert len(quiz["questions"]) == 3
    text = str(quiz).lower()
    for leaked in ("correct", "answer", "explanation"):
        assert leaked not in text


def test_passing_attempt_grades_on_server_and_grants_xp_once(client, seeded):
    headers = make_user(client)
    quiz = _quiz_for(client, headers, _first_lesson(client, headers)["id"])
    answers = _correct_answers(seeded, quiz)
    first = client.post(f"{API}/quizzes/{quiz['id']}/attempts", headers=headers, json={"answers": answers}).json()
    assert first["passed"] and first["score"] == 1.0
    assert (first["xp_awarded"], first["total_xp"]) == (30, 30)
    assert all(r["correct"] and r["explanation"] for r in first["results"])
    retry = client.post(f"{API}/quizzes/{quiz['id']}/attempts", headers=headers, json={"answers": answers}).json()
    assert (retry["passed"], retry["xp_awarded"], retry["total_xp"]) == (True, 0, 30)


def test_failing_attempt_explains_and_can_be_retried(client, seeded):
    headers = make_user(client)
    quiz = _quiz_for(client, headers, _first_lesson(client, headers)["id"])
    bad = client.post(
        f"{API}/quizzes/{quiz['id']}/attempts", headers=headers, json={"answers": _wrong_answers(seeded, quiz)}
    ).json()
    assert not bad["passed"] and bad["xp_awarded"] == 0 and bad["score"] == 0
    assert all(not r["correct"] and r["explanation"] for r in bad["results"])
    good = client.post(
        f"{API}/quizzes/{quiz['id']}/attempts", headers=headers, json={"answers": _correct_answers(seeded, quiz)}
    ).json()
    assert good["passed"] and good["xp_awarded"] == 30


@pytest.mark.parametrize("mutate", ["missing", "extra_question", "bad_index", "not_a_number", "negative"])
def test_invalid_answers_are_rejected(client, seeded, mutate):
    headers = make_user(client)
    quiz = _quiz_for(client, headers, _first_lesson(client, headers)["id"])
    answers = _correct_answers(seeded, quiz)
    first = next(iter(answers))
    if mutate == "missing":
        answers.pop(first)
    elif mutate == "extra_question":
        answers["other-question"] = "0"
    elif mutate == "bad_index":
        answers[first] = "99"
    elif mutate == "not_a_number":
        answers[first] = "abc"
    else:
        answers[first] = "-1"
    r = client.post(f"{API}/quizzes/{quiz['id']}/attempts", headers=headers, json={"answers": answers})
    assert r.status_code == 422
    assert seeded.query(XPEvent).count() == 0


def test_attempt_rejects_unknown_fields_and_unknown_quiz(client, seeded):
    headers = make_user(client)
    assert client.post(f"{API}/quizzes/nope/attempts", headers=headers, json={"answers": {}}).status_code == 404
    quiz = _quiz_for(client, headers, _first_lesson(client, headers)["id"])
    r = client.post(
        f"{API}/quizzes/{quiz['id']}/attempts", headers=headers,
        json={"answers": _correct_answers(seeded, quiz), "xp": 9999},
    )
    assert r.status_code == 422


def test_progress_is_isolated_per_user(client, seeded):
    ana = make_user(client, "ana")
    bia = make_user(client, "bia")
    lesson = _first_lesson(client, ana)
    client.post(f"{API}/lessons/{lesson['id']}/complete", headers=ana)
    quiz = _quiz_for(client, ana, lesson["id"])
    client.post(f"{API}/quizzes/{quiz['id']}/attempts", headers=ana, json={"answers": _correct_answers(seeded, quiz)})

    a = client.get(f"{API}/profile/progress", headers=ana).json()
    b = client.get(f"{API}/profile/progress", headers=bia).json()
    assert (a["total_xp"], a["lessons_completed"], a["lessons_total"]) == (50, 1, len(LESSONS))
    assert a["completed_lesson_ids"] == [lesson["id"]] and a["passed_quiz_ids"] == [quiz["id"]]
    assert (b["total_xp"], b["lessons_completed"], b["passed_quiz_ids"]) == (0, 0, [])
    assert _first_lesson(client, bia)["status"] == "not_started"


# ---- the language of the content follows the language the learner is browsing in ---------------------------------

def _with_language(headers, language):
    return {**headers, "Accept-Language": language}


def test_content_follows_the_requested_language_over_the_profile(client, seeded):
    ana = make_user(client, "ana", "en")  # the profile says English
    pt = _with_language(ana, "pt-BR")
    lesson = _first_lesson(client, ana)
    assert client.get(f"{API}/lessons/{lesson['id']}", headers=ana).json()["language"] == "en"
    body = client.get(f"{API}/lessons/{lesson['id']}", headers=pt).json()
    assert body["language"] == "pt-BR" and body["title"] == "Cliente, Servidor e Banco de Dados"
    assert "Cliente, Servidor e Banco de Dados" in {l["title"] for l in _lessons(client, pt)}
    # ...and the other way round
    bia = make_user(client, "bia", "pt-BR")
    assert client.get(f"{API}/lessons/{lesson['id']}", headers=_with_language(bia, "en")).json()["language"] == "en"


def test_the_quiz_of_the_requested_language_is_served(client, seeded):
    ana = _with_language(make_user(client, "ana", "en"), "pt-BR")
    lesson = _first_lesson(client, ana)
    quiz_id = client.get(f"{API}/lessons/{lesson['id']}", headers=ana).json()["quiz"]["id"]
    assert seeded.get(Quiz, quiz_id).language == "pt-BR"


@pytest.mark.parametrize("value,expected", [("pt", "pt-BR"), ("PT-br", "pt-BR"), ("pt-BR,en;q=0.8", "pt-BR"), ("en-US", None), ("fr", None), ("", None), ("<script>", None)])
def test_accept_language_is_mapped_to_a_known_code_or_ignored(value, expected):
    from app.api.deps import requested_language

    assert requested_language(value) == expected


def test_unsupported_language_falls_back_to_the_profile(client, seeded):
    bia = make_user(client, "bia", "pt-BR")
    lesson = _first_lesson(client, bia)
    body = client.get(f"{API}/lessons/{lesson['id']}", headers=_with_language(bia, "fr")).json()
    assert body["language"] == "pt-BR"


def test_a_requested_language_without_a_translation_falls_back_to_english(client, seeded):
    ana = make_user(client, "ana", "en")
    lesson = _first_lesson(client, ana)
    seeded.query(ContentVersion).filter_by(lesson_id=lesson["id"], language="pt-BR").delete()
    seeded.commit()
    body = client.get(f"{API}/lessons/{lesson['id']}", headers=_with_language(ana, "pt-BR")).json()
    assert body["language"] == "en"


def test_completing_a_lesson_works_whatever_language_it_was_read_in(client, seeded):
    ana = make_user(client, "ana", "en")
    lesson = _first_lesson(client, ana)
    seeded.query(ContentVersion).filter_by(lesson_id=lesson["id"], language="en").delete()  # only pt-BR exists
    seeded.commit()
    assert client.post(f"{API}/lessons/{lesson['id']}/complete", headers=ana).status_code == 200
