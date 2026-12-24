import copy

from app.core.models import Scenario, SimulationRun
from app.modules.simulation import scenarios as scenario_defs
from app.modules.simulation import service as sim_service
from tests.conftest import make_user

API = "/api/v1"


def node(id, type, config=None, x=0, y=0):
    return {"id": id, "type": type, "position": {"x": x, "y": y}, "config": config or {}}


GOOD = {
    "schema_version": "1.0",
    "nodes": [node("c", "browser"), node("s", "api_server", {"capacity_rps": 1000}), node("d", "sql_database", {"capacity_qps": 500})],
    "edges": [{"id": "e1", "source": "c", "target": "s"}, {"id": "e2", "source": "s", "target": "d"}],
}


def _project(client, headers, graph=GOOD):
    r = client.post(f"{API}/architectures", headers=headers, json={"title": "App", "architecture": graph})
    assert r.status_code == 201
    return r.json()["id"]


def _run(client, headers, pid, scenario="steady-traffic", **extra):
    return client.post(f"{API}/simulations/run", headers=headers,
                       json={"architecture_id": pid, "scenario_slug": scenario, **extra})


def test_endpoints_require_auth(client, seeded):
    assert client.get(f"{API}/scenarios").status_code == 401
    assert client.post(f"{API}/simulations/run", json={}).status_code == 401
    assert client.get(f"{API}/simulations?architecture_id=x").status_code == 401
    assert client.get(f"{API}/simulations/x").status_code == 401


def test_scenarios_are_listed_in_a_stable_order(client, seeded):
    body = client.get(f"{API}/scenarios", headers=make_user(client)).json()
    assert [s["slug"] for s in body] == [d["slug"] for d in scenario_defs.SCENARIOS]
    by_slug = {s["slug"]: s for s in body}
    for slug in ("growing-traffic", "popular-pages"):
        assert (by_slug[slug]["requests_per_second"], by_slug[slug]["failure_count"], by_slug[slug]["version"]) == (1500, 0, 1)
    spike = by_slug["traffic-spike"]
    assert (spike["requests_per_second"], spike["failure_count"], spike["version"]) == (3000, 0, 1)
    assert by_slug["server-failure"]["failure_count"] == 1


def test_steady_traffic_is_healthy_and_the_result_is_explained(client, seeded):
    headers = make_user(client)
    pid = _project(client, headers)
    r = _run(client, headers, pid)
    assert r.status_code == 201
    body = r.json()
    assert body["outcome"] == "healthy" and body["success_rate"] == 1.0
    assert body["engine_version"] == "1.0.0" and len(body["input_hash"]) == 64
    assert body["architecture_version_number"] == 1 and body["scenario"]["slug"] == "steady-traffic"
    assert "not_a_benchmark" in body["result"]["assumptions"]
    assert {c["id"] for c in body["result"]["components"]} == {"c", "s", "d"}
    assert body["result"]["recommendations"][0]["code"] == "design_handles_load"


def test_three_scenarios_give_different_and_explainable_results(client, seeded):
    headers = make_user(client)
    pid = _project(client, headers)
    spike = _run(client, headers, pid, "traffic-spike").json()
    server = _run(client, headers, pid, "server-failure").json()
    db = _run(client, headers, pid, "database-failure").json()
    assert spike["outcome"] == "failing" and spike["result"]["bottlenecks"][0]["component_id"] == "s"
    assert any(b["primary"] and b["kind"] == "overloaded" for b in spike["result"]["bottlenecks"])
    assert server["result"]["failed_components"] == ["s"]
    assert any(x["code"] == "single_point_of_failure" for x in server["result"]["recommendations"])
    assert db["result"]["failed_components"] == ["d"] and db["success_rate"] == 0
    assert len({spike["input_hash"], server["input_hash"], db["input_hash"]}) == 3


def test_load_override_is_bounded(client, seeded):
    headers = make_user(client)
    pid = _project(client, headers)
    assert _run(client, headers, pid, requests_per_second=900).json()["scenario"]["requests_per_second"] == 900
    for bad in (0, -5, 100_001):
        assert _run(client, headers, pid, requests_per_second=bad).status_code == 422


def test_same_input_is_reproducible_and_runs_keep_their_snapshot(client, seeded):
    headers = make_user(client)
    pid = _project(client, headers)
    a, b = _run(client, headers, pid).json(), _run(client, headers, pid).json()
    assert a["input_hash"] == b["input_hash"] and a["result"] == b["result"] and a["id"] != b["id"]

    # Change capacities: a new architecture version produces a different hash and result.
    stronger = copy.deepcopy(GOOD)
    stronger["nodes"][2]["config"]["capacity_qps"] = 50
    client.put(f"{API}/architectures/{pid}", headers=headers, json={"architecture": stronger})
    c = _run(client, headers, pid, requests_per_second=400).json()
    assert c["architecture_version_number"] == 2 and c["input_hash"] != a["input_hash"]
    # The earlier run is unchanged and still points at version 1.
    again = client.get(f"{API}/simulations/{a['id']}", headers=headers).json()
    assert again["result"] == a["result"] and again["architecture_version_number"] == 1


def test_moving_components_does_not_change_the_hash(client, seeded):
    headers = make_user(client)
    pid = _project(client, headers)
    before = _run(client, headers, pid).json()
    moved = copy.deepcopy(GOOD)
    for n in moved["nodes"]:
        n["position"] = {"x": 999, "y": -42}
    client.put(f"{API}/architectures/{pid}", headers=headers, json={"architecture": moved})
    after = _run(client, headers, pid).json()
    assert after["architecture_version_number"] == 2
    assert after["input_hash"] == before["input_hash"] and after["result"] == before["result"]


def test_defaults_matter_but_omitting_them_equals_stating_them(client, seeded):
    headers = make_user(client)
    explicit = copy.deepcopy(GOOD)
    implicit = copy.deepcopy(GOOD)
    implicit["nodes"][1]["config"] = {}  # api_server default capacity is 1000 as well
    h1 = _run(client, headers, _project(client, headers, explicit)).json()["input_hash"]
    h2 = _run(client, headers, _project(client, headers, implicit)).json()["input_hash"]
    assert h1 == h2


def test_cyclic_architectures_are_rejected_clearly(client, seeded):
    headers = make_user(client)
    cyc = {
        "schema_version": "1.0",
        "nodes": [node("c", "browser"), node("a", "api_server"), node("b", "api_server")],
        "edges": [{"id": "1", "source": "c", "target": "a"}, {"id": "2", "source": "a", "target": "b"}, {"id": "3", "source": "b", "target": "a"}],
    }
    pid = _project(client, headers, cyc)  # cycles can be saved (only a warning)
    r = _run(client, headers, pid)
    assert r.status_code == 422 and r.json()["detail"] == {"code": "cycle_not_supported"}
    assert client.get(f"{API}/simulations?architecture_id={pid}", headers=headers).json() == []


def test_an_empty_architecture_is_a_valid_but_empty_run(client, seeded):
    headers = make_user(client)
    pid = client.post(f"{API}/architectures", headers=headers, json={"title": "Blank"}).json()["id"]
    body = _run(client, headers, pid).json()
    assert body["success_rate"] == 0
    assert any(r["code"] == "add_client" for r in body["result"]["recommendations"])


def test_not_found_cases_and_validation(client, seeded):
    headers = make_user(client)
    pid = _project(client, headers)
    assert _run(client, headers, "nope").status_code == 404
    assert _run(client, headers, pid, "unknown-scenario").status_code == 404
    assert client.get(f"{API}/simulations/nope", headers=headers).status_code == 404
    assert client.post(f"{API}/simulations/run", headers=headers, json={"architecture_id": pid, "scenario_slug": "steady-traffic", "xp": 9}).status_code == 422
    assert client.get(f"{API}/simulations", headers=headers).status_code == 422  # architecture_id is required


def test_runs_are_private_to_their_owner(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    pid = _project(client, ana)
    run = _run(client, ana, pid).json()
    assert _run(client, bia, pid).status_code == 404
    assert client.get(f"{API}/simulations/{run['id']}", headers=bia).status_code == 404
    assert client.get(f"{API}/simulations?architecture_id={pid}", headers=bia).status_code == 404
    assert client.get(f"{API}/simulations/{run['id']}", headers=ana).status_code == 200


def test_history_is_ordered_paginated_and_bounded(client, seeded):
    headers = make_user(client)
    pid = _project(client, headers)
    first = _run(client, headers, pid, "steady-traffic").json()["id"]
    last = _run(client, headers, pid, "traffic-spike").json()["id"]
    history = client.get(f"{API}/simulations?architecture_id={pid}", headers=headers).json()
    assert [h["id"] for h in history] == [last, first] and history[0]["scenario"]["slug"] == "traffic-spike"
    assert len(client.get(f"{API}/simulations?architecture_id={pid}&limit=1", headers=headers).json()) == 1
    assert client.get(f"{API}/simulations?architecture_id={pid}&limit=500", headers=headers).status_code == 422
    for _ in range(sim_service.MAX_RUNS_PER_PROJECT + 3):
        assert _run(client, headers, pid).status_code == 201
    assert seeded.query(SimulationRun).count() == sim_service.MAX_RUNS_PER_PROJECT  # oldest runs were pruned


def test_running_a_simulation_unlocks_the_simulator_achievement(client, seeded):
    headers = make_user(client)

    def unlocked():
        return {a["code"] for a in client.get(f"{API}/profile/achievements", headers=headers).json() if a["unlocked"]}

    pid = _project(client, headers)
    assert "simulator_pro" not in unlocked()
    _run(client, headers, pid)
    assert "simulator_pro" in unlocked()


def test_scenario_sync_is_idempotent_and_applies_new_versions(seeded, monkeypatch):
    sim_service.sync_scenarios(seeded)
    assert seeded.query(Scenario).filter(Scenario.slug.isnot(None)).count() == len(scenario_defs.SCENARIOS)
    bumped = copy.deepcopy(scenario_defs.SCENARIOS)
    bumped[0].update(version=2, name="Steady traffic (v2)")
    bumped[0]["parameters"]["requests_per_second"] = 450
    monkeypatch.setattr(sim_service, "SCENARIOS", bumped)
    sim_service.sync_scenarios(seeded)
    row = seeded.query(Scenario).filter_by(slug="steady-traffic").one()
    assert (row.version, row.name, row.parameters["requests_per_second"]) == (2, "Steady traffic (v2)", 450)
    assert seeded.query(Scenario).filter(Scenario.slug.isnot(None)).count() == len(scenario_defs.SCENARIOS)


def test_scenario_definitions_reject_unknown_component_types_and_bad_loads():
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        scenario_defs.ScenarioParams.model_validate({"requests_per_second": 10, "failures": [{"component_types": ["warp_drive"]}]})
    with pytest.raises(ValidationError):
        scenario_defs.ScenarioParams.model_validate({"requests_per_second": 0})
