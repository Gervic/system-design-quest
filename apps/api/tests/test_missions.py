from app.core.seed_content import LESSONS
from app.core.models import Mission, MissionProgress, XPEvent
from tests.conftest import finish_mission_1, make_user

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


# XP earned before Mission 2 can be completed: every lesson plus Mission 1.
XP_BEFORE_MISSION_2 = 100 + 20 * len(LESSONS)


def _ready_for_completion(client, headers):
    """Mission 1 done (it needs every lesson), a valid architecture built and the normal-traffic simulation passed."""
    finish_mission_1(client, headers)
    pid = _build_architecture(client, headers)
    _simulate(client, headers, pid)
    return pid


def test_missions_require_auth(client, seeded):
    assert client.get(f"{API}/missions").status_code == 401
    assert client.post(f"{API}/missions/x/complete").status_code == 401


def test_initial_mission_states(client, seeded):
    ms = _missions(client, make_user(client))
    assert [m["order"] for m in ms.values()] == [1, 2, 3, 4, 5]
    # Missions are played in order: only Mission 1 is open, each other one needs the one before it.
    assert ms["how-internet-works"]["status"] == "available"
    for slug in ("build-first-app", "handle-traffic", "make-it-faster", "never-go-down"):
        assert ms[slug]["status"] == "locked"
    # Each mission that is checked by a simulation tells the client which scenario that is (single source of truth).
    assert {slug: m["scenario"] for slug, m in ms.items()} == {
        "how-internet-works": None, "build-first-app": "steady-traffic", "handle-traffic": "growing-traffic",
        "make-it-faster": "popular-pages", "never-go-down": "peak-server-failure",
    }
    reqs = ms["build-first-app"]["requirements"]
    assert {(r["type"], r["met"]) for r in reqs} == {
        ("prerequisite_mission", False), ("complete_lesson", False), ("build_architecture", False), ("simulation_passed", False),
    }


def test_cannot_complete_before_requirements_are_met(client, seeded):
    headers = make_user(client)
    mission = _missions(client, headers)["build-first-app"]
    r = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers)
    assert r.status_code == 409
    assert seeded.query(MissionProgress).count() == 0 and seeded.query(XPEvent).count() == 0


def test_complete_mission_rewards_once_and_updates_career(client, seeded):
    headers = make_user(client)
    mission = _missions(client, headers)["build-first-app"]
    finish_mission_1(client, headers)
    # Lessons alone are not enough: the learner must also build a valid architecture.
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 409
    pid = _build_architecture(client, headers)
    met = {r["type"]: r["met"] for r in _missions(client, headers)["build-first-app"]["requirements"]}
    assert met == {"prerequisite_mission": True, "complete_lesson": True, "build_architecture": True, "simulation_passed": False}
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).status_code == 409  # still must simulate
    _simulate(client, headers, pid)
    met = {r["type"]: r["met"] for r in _missions(client, headers)["build-first-app"]["requirements"]}
    assert all(met.values())

    first = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/missions/{mission['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], first["total_xp"]) == (150, 150 + XP_BEFORE_MISSION_2)
    assert "first_mission" not in first["new_achievements"]  # already earned with Mission 1
    assert (again["xp_awarded"], again["total_xp"], again["new_achievements"]) == (0, 150 + XP_BEFORE_MISSION_2, [])
    assert seeded.query(MissionProgress).count() == 2  # Mission 1 and Mission 2
    assert _missions(client, headers)["build-first-app"]["status"] == "completed"

    progress = client.get(f"{API}/profile/progress", headers=headers).json()
    assert (progress["current_career_level"], progress["level"]) == ("junior_engineer", 1 + (150 + XP_BEFORE_MISSION_2) // 100)
    types = [e["event_type"] for e in client.get(f"{API}/profile/xp-history", headers=headers).json()]
    assert types.count("mission_completed") == 2  # Mission 1 and Mission 2, each rewarded once


def test_coming_soon_and_locked_missions_cannot_be_completed(client, seeded):
    import uuid

    headers = make_user(client)
    # No seeded mission is "coming soon" any more, so create one without playable content.
    module_id = seeded.query(Mission).first().module_id
    seeded.add(Mission(
        id=str(uuid.uuid4()), module_id=module_id, slug="future-mission", title="Future", order=99, xp_reward=50, is_active=True,
    ))
    seeded.commit()
    ms = _missions(client, headers)
    assert ms["future-mission"]["status"] == "coming_soon"
    for slug in ("future-mission", "how-internet-works", "handle-traffic", "make-it-faster"):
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
    finish_mission_1(client, headers)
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
    finish_mission_1(client, headers)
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
    finish_mission_1(client, bia)
    _build_architecture(client, bia)  # bia built it too, but never ran the simulation
    mission = _missions(client, bia)["build-first-app"]
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=bia).status_code == 409


def test_progress_is_per_user_and_unknown_mission_is_404(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    mission = _missions(client, ana)["build-first-app"]
    _ready_for_completion(client, ana)
    assert client.post(f"{API}/missions/{mission['id']}/complete", headers=ana).status_code == 200
    assert _missions(client, bia)["build-first-app"]["status"] == "locked"  # bia has not done Mission 1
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
    assert seeded.query(MissionProgress).count() == 3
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


# ---- Mission 4: Make It Faster ----
def _cached_graph(hit_ratio=0.8, cache_on_both_servers=True):
    graph = _scaled_graph(database_qps=500)  # the default-sized database is the bottleneck to solve
    graph["nodes"].append({"id": "ca", "type": "cache", "position": {"x": 2, "y": 3}, "config": {"hit_ratio": hit_ratio}})
    graph["edges"].append({"id": "c0", "source": "s0", "target": "ca"})
    if cache_on_both_servers:
        graph["edges"].append({"id": "c1", "source": "s1", "target": "ca"})
    return graph


def _finish_mission_3(client, headers):
    _finish_mission_2(client, headers)
    pid = _build_architecture(client, headers, _scaled_graph())
    _simulate(client, headers, pid, "growing-traffic")
    m3 = _missions(client, headers)["handle-traffic"]
    assert client.post(f"{API}/missions/{m3['id']}/complete", headers=headers).status_code == 200


def test_mission_4_needs_mission_3_lessons_a_cache_and_a_healthy_popular_pages_run(client, seeded):
    headers = make_user(client)
    m4 = _missions(client, headers)["make-it-faster"]
    assert m4["status"] == "locked"
    assert {(r["type"], r["value"]) for r in m4["requirements"]} == {
        ("prerequisite_mission", "handle-traffic"), ("complete_lesson", "latency-and-bottlenecks"),
        ("complete_lesson", "caching-basics"), ("build_architecture", "make-it-faster"),
        ("simulation_passed", "make-it-faster"),
    }

    _finish_mission_3(client, headers)
    m4 = _missions(client, headers)["make-it-faster"]
    assert m4["status"] == "available"
    met = _met(client, headers, "make-it-faster")
    assert not met[("build_architecture", "make-it-faster")]  # the scaled design has no cache yet

    pid = _build_architecture(client, headers, _cached_graph())
    assert _met(client, headers, "make-it-faster")[("build_architecture", "make-it-faster")]
    _simulate(client, headers, pid, "growing-traffic")  # another mission's scenario does not count
    assert not _met(client, headers, "make-it-faster")[("simulation_passed", "make-it-faster")]
    assert client.post(f"{API}/missions/{m4['id']}/complete", headers=headers).status_code == 409

    _simulate(client, headers, pid, "popular-pages")
    assert all(_met(client, headers, "make-it-faster").values())
    first = client.post(f"{API}/missions/{m4['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/missions/{m4['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], again["xp_awarded"]) == (180, 0)
    assert seeded.query(MissionProgress).count() == 4


def test_the_cache_is_what_removes_the_database_bottleneck(client, seeded):
    headers = make_user(client)
    run = lambda graph: _simulate(client, headers, _build_architecture(client, headers, graph), "popular-pages")["result"]

    without = run(_scaled_graph(database_qps=500))
    assert without["outcome"] == "failing"
    assert any(b["component_type"] == "sql_database" for b in without["bottlenecks"])
    assert any(r["code"] == "add_cache" for r in without["recommendations"])

    both = run(_cached_graph())
    assert both["outcome"] == "healthy" and both["metrics"]["database_queries_per_second"] == 300

    # A cache that only one server uses leaves half of the traffic on the database; a poor hit ratio helps little.
    assert run(_cached_graph(cache_on_both_servers=False))["outcome"] != "healthy"
    assert run(_cached_graph(hit_ratio=0.5))["outcome"] != "healthy"


# ---- Mission 5: Never Go Down ----
def _servers_graph(servers, capacity_rps=1000):
    graph = _scaled_graph(servers=servers)
    for n in graph["nodes"]:
        if n["type"] == "api_server":
            n["config"] = {"capacity_rps": capacity_rps}
    return graph


def _finish_mission_4(client, headers):
    _finish_mission_3(client, headers)
    pid = _build_architecture(client, headers, _cached_graph())
    _simulate(client, headers, pid, "popular-pages")
    m4 = _missions(client, headers)["make-it-faster"]
    assert client.post(f"{API}/missions/{m4['id']}/complete", headers=headers).status_code == 200


def test_mission_5_needs_spare_capacity_to_survive_a_server_failure(client, seeded):
    headers = make_user(client)
    m5 = _missions(client, headers)["never-go-down"]
    assert m5["status"] == "locked"
    assert {(r["type"], r["value"]) for r in m5["requirements"]} == {
        ("prerequisite_mission", "make-it-faster"), ("complete_lesson", "redundancy-and-failover"),
        ("complete_lesson", "availability-and-spare-capacity"), ("build_architecture", "never-go-down"),
        ("simulation_passed", "never-go-down"),
    }

    _finish_mission_4(client, headers)
    m5 = _missions(client, headers)["never-go-down"]
    assert m5["status"] == "available"

    # Two servers behind a balancer meet the structure, but one failure leaves too little capacity.
    two = _build_architecture(client, headers, _servers_graph(2))
    assert _met(client, headers, "never-go-down")[("build_architecture", "never-go-down")]
    result = _simulate(client, headers, two, "peak-server-failure")["result"]
    assert result["outcome"] == "degraded" and result["failed_components"] == ["s0"]
    assert any(r["code"] == "add_application_servers" for r in result["recommendations"])
    assert not _met(client, headers, "never-go-down")[("simulation_passed", "never-go-down")]
    assert client.post(f"{API}/missions/{m5['id']}/complete", headers=headers).status_code == 409

    # Another mission's scenario does not count, even when healthy.
    three = _build_architecture(client, headers, _servers_graph(3))
    _simulate(client, headers, three, "growing-traffic")
    assert not _met(client, headers, "never-go-down")[("simulation_passed", "never-go-down")]

    result = _simulate(client, headers, three, "peak-server-failure")["result"]
    assert result["outcome"] == "healthy"
    assert any(r["code"] == "failure_absorbed" for r in result["recommendations"])
    assert all(_met(client, headers, "never-go-down").values())
    first = client.post(f"{API}/missions/{m5['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/missions/{m5['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], again["xp_awarded"]) == (220, 0)
    assert seeded.query(MissionProgress).count() == 5


def test_spare_capacity_can_also_come_from_bigger_servers(client, seeded):
    """Several designs satisfy the same requirement: what matters is surviving the failure."""
    headers = make_user(client)
    big = _build_architecture(client, headers, _servers_graph(2, capacity_rps=2000))
    assert _simulate(client, headers, big, "peak-server-failure")["result"]["outcome"] == "healthy"
    one = _build_architecture(client, headers, _servers_graph(1))
    assert _simulate(client, headers, one, "peak-server-failure")["result"]["outcome"] == "failing"


# ---- Mission 1: How the Internet Works ----
def _internet_graph(order=("c", "i", "n", "s")):
    nodes = {
        "c": {"id": "c", "type": "browser", "position": {"x": 0, "y": 0}},
        "i": {"id": "i", "type": "internet", "position": {"x": 1, "y": 0}},
        "n": {"id": "n", "type": "dns", "position": {"x": 2, "y": 0}},
        "s": {"id": "s", "type": "server", "position": {"x": 3, "y": 0}},
    }
    edges = [{"id": f"e{k}", "source": a, "target": b} for k, (a, b) in enumerate(zip(order, order[1:]))]
    return {"schema_version": "1.0", "nodes": list(nodes.values()), "edges": edges}


def test_mission_1_needs_three_lessons_and_a_route_through_the_internet_and_dns(client, seeded):
    headers = make_user(client)
    m1 = _missions(client, headers)["how-internet-works"]
    assert {(r["type"], r["value"]) for r in m1["requirements"]} == {
        ("complete_lesson", "what-is-the-internet"), ("complete_lesson", "ip-addresses-and-dns"),
        ("complete_lesson", "how-http-works"), ("build_architecture", "how-internet-works"),
    }
    assert m1["status"] == "available"
    assert client.post(f"{API}/missions/{m1['id']}/complete", headers=headers).status_code == 409

    _complete_all_lessons(client, headers)
    assert client.post(f"{API}/missions/{m1['id']}/complete", headers=headers).status_code == 409  # no design yet

    # The client-server-database design of Mission 2 does not show the route through the internet and DNS.
    _build_architecture(client, headers, GOOD_GRAPH)
    assert not _met(client, headers, "how-internet-works")[("build_architecture", "how-internet-works")]
    # Nor does a route that skips DNS (the internet connects straight to the server).
    skip = _internet_graph()
    skip["nodes"] = [n for n in skip["nodes"] if n["id"] != "n"]
    skip["edges"] = [{"id": "e0", "source": "c", "target": "i"}, {"id": "e1", "source": "i", "target": "s"}]
    _build_architecture(client, headers, skip)
    assert not _met(client, headers, "how-internet-works")[("build_architecture", "how-internet-works")]

    _build_architecture(client, headers, _internet_graph())
    assert all(_met(client, headers, "how-internet-works").values())
    first = client.post(f"{API}/missions/{m1['id']}/complete", headers=headers).json()
    again = client.post(f"{API}/missions/{m1['id']}/complete", headers=headers).json()
    assert (first["xp_awarded"], again["xp_awarded"]) == (100, 0)
    # Mission 1 needs no simulation: completing it did not require one.
    assert seeded.query(MissionProgress).count() == 1


def test_missions_are_played_in_order_starting_with_mission_1(client, seeded):
    headers = make_user(client)
    m2 = _missions(client, headers)["build-first-app"]
    assert m2["status"] == "locked"
    assert ("prerequisite_mission", "how-internet-works") in {(r["type"], r["value"]) for r in m2["requirements"]}
    # Even with its own lessons, design and simulation done, Mission 2 cannot be completed first.
    _complete_all_lessons(client, headers)
    pid = _build_architecture(client, headers)
    _simulate(client, headers, pid)
    assert client.post(f"{API}/missions/{m2['id']}/complete", headers=headers).status_code == 409
    assert seeded.query(MissionProgress).count() == 0

    _build_architecture(client, headers, _internet_graph())
    m1 = _missions(client, headers)["how-internet-works"]
    assert client.post(f"{API}/missions/{m1['id']}/complete", headers=headers).status_code == 200
    assert _missions(client, headers)["build-first-app"]["status"] == "available"
    assert client.post(f"{API}/missions/{m2['id']}/complete", headers=headers).status_code == 200
