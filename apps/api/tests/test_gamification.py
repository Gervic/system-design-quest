import pytest

from app.modules.gamification import levels
from app.modules.gamification.service import evaluate_achievements, grant_xp
from tests.conftest import make_user

API = "/api/v1"


@pytest.mark.parametrize(
    "xp,career",
    [(0, "tech_explorer"), (149, "tech_explorer"), (150, "junior_engineer"), (499, "junior_engineer"),
     (500, "software_engineer"), (1200, "senior_engineer"), (2500, "solution_architect"), (99999, "solution_architect")],
)
def test_career_thresholds(xp, career):
    assert levels.career_for(xp) == career


def test_next_career_and_levels():
    assert levels.next_career(100) == ("junior_engineer", 50)
    assert levels.next_career(2500) is None
    assert (levels.level_for(0), levels.level_for(99), levels.level_for(100), levels.level_for(250)) == (1, 1, 2, 3)
    assert levels.xp_into_level(250) == 50


def test_grant_xp_updates_balance_and_career_once(client, seeded):
    from app.core.models import Profile, User

    make_user(client)
    user = seeded.query(User).one()
    assert grant_xp(seeded, user.id, "test", "src-1", 200, "t") is True
    assert grant_xp(seeded, user.id, "test", "src-1", 200, "t") is False  # same source: no double award
    seeded.commit()
    profile = seeded.query(Profile).one()
    assert (profile.total_xp, profile.current_career_level) == (200, "junior_engineer")


def test_progress_exposes_career_summary(client, seeded):
    headers = make_user(client)
    body = client.get(f"{API}/profile/progress", headers=headers).json()
    assert (body["current_career_level"], body["level"], body["xp_into_level"]) == ("tech_explorer", 1, 0)
    assert (body["next_career_level"], body["xp_to_next_career_level"]) == ("junior_engineer", 150)


def test_xp_history_is_paginated_bounded_and_private(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    tracks = client.get(f"{API}/tracks", headers=ana).json()
    lessons = [l for t in tracks for m in t["modules"] for l in m["lessons"]]
    for lesson in lessons:
        client.post(f"{API}/lessons/{lesson['id']}/complete", headers=ana)

    history = client.get(f"{API}/profile/xp-history", headers=ana).json()
    assert len(history) == len(lessons) and all(e["event_type"] == "lesson_completed" and e["xp_amount"] == 20 for e in history)
    assert len(client.get(f"{API}/profile/xp-history?limit=1", headers=ana).json()) == 1
    assert len(client.get(f"{API}/profile/xp-history?limit=1&offset=1", headers=ana).json()) == 1
    assert client.get(f"{API}/profile/xp-history?limit=500", headers=ana).status_code == 422
    assert client.get(f"{API}/profile/xp-history", headers=bia).json() == []
    assert client.get(f"{API}/profile/xp-history").status_code == 401


def test_achievements_unlock_from_progress_and_are_idempotent(client, seeded):
    headers = make_user(client)
    before = {a["code"]: a["unlocked"] for a in client.get(f"{API}/profile/achievements", headers=headers).json()}
    assert before["first_steps"] is False and "xp_collector" in before

    lesson = client.get(f"{API}/tracks", headers=headers).json()[0]["modules"]
    lesson_id = next(l["id"] for m in lesson for l in m["lessons"])
    client.post(f"{API}/lessons/{lesson_id}/complete", headers=headers)
    client.post(f"{API}/lessons/{lesson_id}/complete", headers=headers)

    after = {a["code"]: a for a in client.get(f"{API}/profile/achievements", headers=headers).json()}
    assert after["first_steps"]["unlocked"] and after["first_steps"]["unlocked_at"]
    # Achievements whose features do not exist yet must not unlock.
    assert not after["architecture_builder"]["unlocked"] and not after["simulator_pro"]["unlocked"]

    from app.core.models import User, UserAchievement

    user = seeded.query(User).one()
    assert evaluate_achievements(seeded, user.id) == []  # nothing new on re-evaluation
    assert seeded.query(UserAchievement).count() == 1


def test_achievements_are_per_user(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    tracks = client.get(f"{API}/tracks", headers=ana).json()
    lesson_id = next(l["id"] for m in tracks[0]["modules"] for l in m["lessons"])
    client.post(f"{API}/lessons/{lesson_id}/complete", headers=ana)
    unlocked_bia = [a for a in client.get(f"{API}/profile/achievements", headers=bia).json() if a["unlocked"]]
    assert unlocked_bia == []
