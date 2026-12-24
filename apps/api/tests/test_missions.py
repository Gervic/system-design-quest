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


def _simulate(client, headers, pid, scenario="steady-traffic", **extra):
    r = client.post(f"{API}/simulations/run", headers=headers, json={"architecture_id": pid, "scenario_slug": scenario, **extra})
    assert r.status_code == 201
    return r.json()


def _ready_for_completion(client, headers):
    """Lessons done, a valid architecture built and the normal-traffic simulation passed."""
    _complete_all_lessons(client, headers)
    pid = _build_architecture(client, headers)
    _simulate(client, headers, pid)
    return pid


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
    assert ms["handle-traffic"]["status"] == "locked"  # playable, but needs "Build Your First App" first
    reqs = ms["build-first-app"]["requirements"]
    assert {(r["type"], r["met"]) for r in reqs} == {("complete_lesson", False), ("build_architecture", False), ("simulation_passed", False)}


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
    pid = _build_architecture(client, headers)
    met = {r["type"]: r["met"] for r in _missions(client, headers)["build-first-app"]["requirements"]}
    assert met == {"complete_lesson": True, "build_architecture": True, "simulation_passed": False}
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 409  # still must simulate
    _simulate(client, headers, pid)
    met = {r["type"]: r["met"] for r in _missions(client, headers)["build-first-app"]["requirements"]}
    assert all(met.values())

    first = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], first["total_xp"]) == (150, 230)
    assert "first_mission" in first["new_achievements"]
    assert (again["xp_awarded"], again["total_xp"], again["new_achievements"]) == (0, 230, [])
    assert seeded.query(MissionProgress).count() == 1
    assert _missions(client, headers)["build-first-app"]["status"] == "completed"

    progress = client.get(f"{API}/profile/progress", headers=headers).json()
    assert (progress["current_career_level"], progress["level"]) == ("junior_engineer", 3)
    types = [e["event_type"] for e in client.get(f"{API}/profile/xp-history", headers=headers).json()]
    assert types.count("mission_completed") == 1


def test_coming_soon_and_locked_missions_cannot_be_completed(client, seeded):
    headers = make_user(client)
    ms = _missions(client, headers)
    for slug in ("how-internet-works", "handle-traffic", "make-it-faster"):
        assert client.post(f"{API}/missions/{ms[slug]['id']}/complete", headers=headers).status_code == 409
    assert seeded.query(XPEvent).count() == 0


def test_locked_status_when_unlock_requirement_unmet(client, seeded):
    from app.core.models import MissionRequirement
    import uuid

    headers = make_user(client)
    mission = seeded.query(Mission).filter_by(slug="build-first-app").one()
    seeded.add(MissionRequirement(id=str(uuid.uuid4()), mission_id=mission.id, type="min_xp", value="1000"))
    seeded.commit()
    _ready_for_completion(client, headers)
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
    _ready_for_completion(client, headers)
    m = _missions(client, headers)["build-first-app"]
    assert any(r["type"] == "build_architecture" and not r["met"] for r in m["requirements"])
    assert client.post(f"{API}/missions/{m['id']}/complete", headers=headers).status_code == 409


def test_an_incomplete_or_invalid_architecture_does_not_count(client, seeded):
    headers = make_user(client)
    mission = _missions(client, headers)["build-first-app"]
    _complete_all_lessons(client, headers)
    partial = {**GOOD_GRAPH, "nodes": GOOD_GRAPH["nodes"][:2], "edges": GOOD_GRAPH["edges"][:1]}  # no database yet
    pid = _build_architecture(client, headers, partial)
    _simulate(client, headers, pid)  # a healthy run, but of an incomplete design
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 409
    # Finishing the design is not enough by itself: the simulation must be of the finished version.
    client.put(f"{API}/architectures/{pid}", headers=headers, json={"architecture": GOOD_GRAPH})
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 409
    _simulate(client, headers, pid)
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 200


def test_only_a_healthy_normal_traffic_simulation_counts(client, seeded):
    headers = make_user(client)
    mission = _missions(client, headers)["build-first-app"]
    _complete_all_lessons(client, headers)
    pid = _build_architecture(client, headers)
    complete = lambda: client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code  # noqa: E731
    _simulate(client, headers, pid, "traffic-spike")  # a different scenario (and it fails)
    assert complete() == 409
    _simulate(client, headers, pid, "server-failure")
    assert complete() == 409
    _simulate(client, headers, pid, requests_per_second=1)  # trivially easy load: below the scenario's default
    assert complete() == 409
    _simulate(client, headers, pid, requests_per_second=3000)  # more load than normal that the design cannot take
    assert complete() == 409
    weak = {**GOOD_GRAPH, "nodes": GOOD_GRAPH["nodes"][:2] + [{**GOOD_GRAPH["nodes"][2], "config": {"capacity_qps": 10}}]}
    weak_pid = _build_architecture(client, headers, weak)
    assert _simulate(client, headers, weak_pid)["outcome"] != "healthy"  # a design that fails normal traffic
    assert complete() == 409
    _simulate(client, headers, pid)  # the real thing
    assert complete() == 200


def test_another_users_architecture_does_not_count(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    ana_pid = _build_architecture(client, ana)
    _simulate(client, ana, ana_pid)
    _complete_all_lessons(client, bia)
    _build_architecture(client, bia)  # bia built it too, but never ran the simulation
    mission = _missions(client, bia)["build-first-app"]
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=bia).status_code == 409


def test_progress_is_per_user_and_unknown_mission_is_404(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    mission = _missions(client, ana)["build-first-app"]
    _ready_for_completion(client, ana)
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=ana).status_code == 200
    assert _missions(client, bia)["build-first-app"]["status"] == "available"
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=bia).status_code == 409
    assert client.get(f"{API}/missions/nope", headers=ana).status_code == 404
    assert client.post(f"{API}/missions/nope/complete", headers=ana).status_code == 404


# ---- Mission 3: Handle the Traffic ----
def _scaled_graph(database_qps=5000, servers=2):
    nodes = [
        {"id": "c", "type": "browser", "position": {"x": 0, "y": 0}},
        {"id": "lb", "type": "load_balancer", "position": {"x": 1, "y": 0}},
        {"id": "d", "type": "sql_database", "position": {"x": 3, "y": 0}, "config": {"capacity_qps": database_qps}},
    ]
    edges = [{"id": "e0", "source": "c", "target": "lb"}]
    for i in range(servers):
        nodes.append({"id": f"s{i}", "type": "api_server", "position": {"x": 2, "y": i}})
        edges += [{"id": f"a{i}", "source": "lb", "target": f"s{i}"}, {"id": f"b{i}", "source": f"s{i}", "target": "d"}]
    return {"schema_version": "1.0", "nodes": nodes, "edges": edges}


def _finish_mission_2(client, headers):
    _ready_for_completion(client, headers)
    m2 = _missions(client, headers)["build-first-app"]
    assert client.post(f"{API}/missions/{m2['id']}/complete", headers=headers).status_code == 200


def _met(client, headers, slug):
    return {(r["type"], r["value"]): r["met"] for r in _missions(client, headers)[slug]["requirements"]}


def test_mission_3_is_locked_until_mission_2_and_then_needs_lessons_design_and_simulation(client, seeded):
    headers = make_user(client)
    m3 = _missions(client, headers)["handle-traffic"]
    assert m3["status"] == "locked"
    assert {(r["type"], r["value"]) for r in m3["requirements"]} == {
        ("prerequisite_mission", "build-first-app"), ("complete_lesson", "scaling-up-and-out"),
        ("complete_lesson", "load-balancer-basics"), ("build_architecture", "handle-traffic"),
        ("simulation_passed", "handle-traffic"),
    }

    _finish_mission_2(client, headers)
    m3 = _missions(client, headers)["handle-traffic"]
    assert m3["status"] == "available"
    met = _met(client, headers, "handle-traffic")
    assert met[("complete_lesson", "load-balancer-basics")] and met[("prerequisite_mission", "build-first-app")]
    # The basic client-server-database design from mission 2 is not enough here.
    assert not met[("build_architecture", "handle-traffic")] and not met[("simulation_passed", "handle-traffic")]
    assert client.post(f"{API}/missions/{m3['id']}/complete", headers=headers).status_code == 409

    pid = _build_architecture(client, headers, _scaled_graph())
    assert _met(client, headers, "handle-traffic")[("build_architecture", "handle-traffic")]
    # Normal traffic is the wrong scenario for this mission: it does not count.
    _simulate(client, headers, pid, "steady-traffic")
    assert not _met(client, headers, "handle-traffic")[("simulation_passed", "handle-traffic")]
    assert client.post(f"{API}/missions/{m3['id']}/complete", headers=headers).status_code == 409

    _simulate(client, headers, pid, "growing-traffic")
    assert all(_met(client, headers, "handle-traffic").values())
    first = client.post(f"{API}/missions/{m3['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/missions/{m3['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], again["xp_awarded"]) == (200, 0)
    assert seeded.query(MissionProgress).count() == 2
    assert _missions(client, headers)["handle-traffic"]["status"] == "completed"


def test_mission_3_needs_a_healthy_run_on_a_design_that_scales(client, seeded):
    headers = make_user(client)
    _finish_mission_2(client, headers)

    # Right structure, but the small default database cannot take the traffic: the run is not healthy.
    weak_db = _build_architecture(client, headers, _scaled_graph(database_qps=500))
    run = _simulate(client, headers, weak_db, "growing-traffic")
    assert run["result"]["outcome"] != "healthy"
    assert not _met(client, headers, "handle-traffic")[("simulation_passed", "handle-traffic")]

    # A healthy run of a design that does not satisfy the mission's rules (one server) does not count either.
    single = _build_architecture(client, headers, GOOD_GRAPH)
    _simulate(client, headers, single, "growing-traffic")
    assert not _met(client, headers, "handle-traffic")[("simulation_passed", "handle-traffic")]

    # A lower load than the scenario's default does not count.
    ok = _build_architecture(client, headers, _scaled_graph())
    _simulate(client, headers, ok, "growing-traffic", requests_per_second=100)
    assert not _met(client, headers, "handle-traffic")[("simulation_passed", "handle-traffic")]
    _simulate(client, headers, ok, "growing-traffic")
    assert _met(client, headers, "handle-traffic")[("simulation_passed", "handle-traffic")]


def test_scaling_out_is_what_makes_the_growing_traffic_scenario_healthy(client, seeded):
    headers = make_user(client)
    one = _simulate(client, headers, _build_architecture(client, headers, _scaled_graph(servers=1)), "growing-traffic")
    two = _simulate(client, headers, _build_architecture(client, headers, _scaled_graph(servers=2)), "growing-traffic")
    assert one["result"]["outcome"] == "degraded" and one["result"]["metrics"]["success_rate"] < 0.99
    assert two["result"]["outcome"] == "healthy" and two["result"]["metrics"]["success_rate"] == 1.0
