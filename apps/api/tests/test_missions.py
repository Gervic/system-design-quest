from app.core.models import Mission, MissionProgress, XPEvent
from tests.conftest import make_user

API = "/api/v1"


def _missions(client, headers):
    return {m["slug"]: m for m in client.get(f"{API}/missions", headers=headers).json()}


def _complete_all_lessons(client, headers):
    tracks = client.get(f"{API}/tracks", headers=headers).json()
    for m in tracks[0]["modules"]:
        for lesson in m["lessons"]:
            client.post(f"{API}/lessons/{lesson['id']}/complete", headers=headers)


GOOD_GRAPH = {
    "schema_version": "1.0",
    "nodes": [
        {"id": "c", "type": "browser", "position": {"x": 0, "y": 0}},
        {"id": "s", "type": "api_server", "position": {"x": 1, "y": 0}},
        {"id": "d", "type": "sql_database", "position": {"x": 2, "y": 0}},
    ],
    "edges": [{"id": "e1", "source": "c", "target": "s"}, {"id": "e2", "source": "s", "target": "d"}],
}


def _build_architecture(client, headers, graph=GOOD_GRAPH):
    r = client.post(f"{API}/architectures", headers=headers, json={"title": "App", "architecture": graph})
    assert r.status_code == 201
    return r.json()["id"]


def test_missions_require_auth(client, seeded):
    assert client.get(f"{API}/missions").status_code == 401
    assert client.post(f"{API}/missions/x/complete").status_code == 401


def test_initial_mission_states(client, seeded):
    ms = _missions(client, make_user(client))
    assert [m["order"] for m in ms.values()] == [1, 2, 3, 4, 5]
    # Mission 02 has no unlock requirements: it is available as soon as it has playable content.
    assert ms["build-first-app"]["status"] == "available"
    # Missions without playable content are never completable.
    assert ms["how-internet-works"]["status"] == "coming_soon"
    assert ms["handle-traffic"]["status"] == "coming_soon"
    reqs = ms["build-first-app"]["requirements"]
    assert {(r["type"], r["met"]) for r in reqs} == {("complete_lesson", False), ("build_architecture", False)}


def test_cannot_complete_before_requirements_are_met(client, seeded):
    headers = make_user(client)
    mission = _missions(client, headers)["build-first-app"]
    r = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers)
    assert r.status_code == 409
    assert seeded.query(MissionProgress).count() == 0 and seeded.query(XPEvent).count() == 0


def test_complete_mission_rewards_once_and_updates_career(client, seeded):
    headers = make_user(client)
    mission = _missions(client, headers)["build-first-app"]
    _complete_all_lessons(client, headers)
    # Lessons alone are not enough: the learner must also build a valid architecture.
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 409
    _build_architecture(client, headers)
    met = {r["type"]: r["met"] for r in _missions(client, headers)["build-first-app"]["requirements"]}
    assert met == {"complete_lesson": True, "build_architecture": True}

    first = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], first["total_xp"]) == (150, 190)
    assert "first_mission" in first["new_achievements"]
    assert (again["xp_awarded"], again["total_xp"], again["new_achievements"]) == (0, 190, [])
    assert seeded.query(MissionProgress).count() == 1
    assert _missions(client, headers)["build-first-app"]["status"] == "completed"

    progress = client.get(f"{API}/profile/progress", headers=headers).json()
    assert (progress["current_career_level"], progress["level"]) == ("junior_engineer", 2)
    types = [e["event_type"] for e in client.get(f"{API}/profile/xp-history", headers=headers).json()]
    assert types.count("mission_completed") == 1


def test_coming_soon_and_locked_missions_cannot_be_completed(client, seeded):
    headers = make_user(client)
    ms = _missions(client, headers)
    for slug in ("how-internet-works", "handle-traffic"):
        assert client.post(f"{API}/missions/{ms[slug]['id']}/complete", headers=headers).status_code == 409
    assert seeded.query(XPEvent).count() == 0


def test_locked_status_when_unlock_requirement_unmet(client, seeded):
    from app.core.models import MissionRequirement
    import uuid

    headers = make_user(client)
    mission = seeded.query(Mission).filter_by(slug="build-first-app").one()
    seeded.add(MissionRequirement(id=str(uuid.uuid4()), mission_id=mission.id, type="min_xp", value="1000"))
    seeded.commit()
    _complete_all_lessons(client, headers)
    _build_architecture(client, headers)
    m = _missions(client, headers)["build-first-app"]
    assert m["status"] == "locked"  # lessons done, but the XP gate is not met
    assert client.post(f"{API}/missions/{m['id']}/complete", headers=headers).status_code == 409


def test_unknown_requirement_types_never_unlock(client, seeded):
    from app.core.models import MissionRequirement
    import uuid

    headers = make_user(client)
    mission = seeded.query(Mission).filter_by(slug="build-first-app").one()
    seeded.add(MissionRequirement(id=str(uuid.uuid4()), mission_id=mission.id, type="build_architecture", value="x"))
    seeded.commit()
    _complete_all_lessons(client, headers)
    _build_architecture(client, headers)
    m = _missions(client, headers)["build-first-app"]
    assert any(r["type"] == "build_architecture" and not r["met"] for r in m["requirements"])
    assert client.post(f"{API}/missions/{m['id']}/complete", headers=headers).status_code == 409


def test_an_incomplete_or_invalid_architecture_does_not_count(client, seeded):
    headers = make_user(client)
    mission = _missions(client, headers)["build-first-app"]
    _complete_all_lessons(client, headers)
    partial = {**GOOD_GRAPH, "nodes": GOOD_GRAPH["nodes"][:2], "edges": GOOD_GRAPH["edges"][:1]}  # no database yet
    pid = _build_architecture(client, headers, partial)
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 409
    # Finishing it (a new saved version) is what unlocks completion.
    client.put(f"{API}/architectures/{pid}", headers=headers, json={"architecture": GOOD_GRAPH})
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 200


def test_another_users_architecture_does_not_count(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    _build_architecture(client, ana)
    _complete_all_lessons(client, bia)
    mission = _missions(client, bia)["build-first-app"]
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=bia).status_code == 409


def test_progress_is_per_user_and_unknown_mission_is_404(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    mission = _missions(client, ana)["build-first-app"]
    _complete_all_lessons(client, ana)
    _build_architecture(client, ana)
    client.post(f"{API}/missions/{mission['id']}/complete", headers=ana)
    assert _missions(client, bia)["build-first-app"]["status"] == "available"
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=bia).status_code == 409
    assert client.get(f"{API}/missions/nope", headers=ana).status_code == 404
    assert client.post(f"{API}/missions/nope/complete", headers=ana).status_code == 404
