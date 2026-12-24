from app.core.models import ArchitectureProject, ArchitectureVersion, Mission
from tests.conftest import make_user

API = "/api/v1"


def node(id, type, config=None):
    return {"id": id, "type": type, "position": {"x": 10.5, "y": 20}, "config": config or {}}


GOOD = {
    "schema_version": "1.0",
    "nodes": [node("c", "browser"), node("s", "api_server", {"capacity_rps": 1500}), node("d", "sql_database")],
    "edges": [{"id": "e1", "source": "c", "target": "s"}, {"id": "e2", "source": "s", "target": "d"}],
}


def _create(client, headers, **extra):
    return client.post(f"{API}/architectures", headers=headers, json={"title": "My app", "architecture": GOOD, **extra})


def test_endpoints_require_auth(client, seeded):
    assert client.get(f"{API}/components").status_code == 401
    assert client.get(f"{API}/architectures").status_code == 401
    assert client.post(f"{API}/architectures", json={"title": "x"}).status_code == 401
    assert client.post(f"{API}/architectures/validate", json={}).status_code == 401
    assert client.put(f"{API}/architectures/x", json={}).status_code == 401
    assert client.delete(f"{API}/architectures/x").status_code == 401


def test_component_catalog(client, seeded):
    comps = {c["type"]: c for c in client.get(f"{API}/components", headers=make_user(client)).json()}
    assert set(comps) >= {"browser", "mobile_app", "internet", "dns", "api_server", "server", "load_balancer",
                          "sql_database", "cache", "message_queue", "background_worker"}
    assert comps["api_server"]["simulated"] is True and comps["message_queue"]["simulated"] is False
    rps = next(f for f in comps["api_server"]["config"] if f["name"] == "capacity_rps")
    assert (rps["kind"], rps["unit"], rps["minimum"]) == ("int", "requests/second", 1)
    assert "sql_database" in comps["api_server"]["connects_to"] and comps["sql_database"]["connects_to"] == []


def test_create_get_and_list(client, seeded):
    headers = make_user(client)
    created = _create(client, headers)
    assert created.status_code == 201
    body = created.json()
    assert body["version_number"] == 1 and body["issues"] == [] and body["architecture"]["nodes"][1]["config"] == {"capacity_rps": 1500}
    got = client.get(f"{API}/architectures/{body['id']}", headers=headers).json()
    assert got["architecture"] == body["architecture"]
    listing = client.get(f"{API}/architectures", headers=headers).json()
    assert [p["id"] for p in listing] == [body["id"]] and "architecture" not in listing[0]


def test_create_empty_project_defaults_to_an_empty_graph(client, seeded):
    headers = make_user(client)
    body = client.post(f"{API}/architectures", headers=headers, json={"title": "  Blank  "}).json()
    assert body["title"] == "Blank" and body["architecture"]["nodes"] == []
    assert [i["code"] for i in body["issues"]] == ["empty_architecture"]


def test_create_rejects_invalid_input(client, seeded):
    headers = make_user(client)
    assert client.post(f"{API}/architectures", headers=headers, json={"title": "   "}).status_code == 422
    assert client.post(f"{API}/architectures", headers=headers, json={"title": "x", "owner": "someone"}).status_code == 422
    assert _create(client, headers, mission_id="not-a-mission").json()["detail"] == {"code": "invalid_mission"}
    bad = {**GOOD, "edges": [{"id": "e1", "source": "c", "target": "d"}]}
    r = client.post(f"{API}/architectures", headers=headers, json={"title": "x", "architecture": bad})
    assert r.status_code == 422
    assert r.json()["detail"]["issues"][0]["code"] == "connection_not_allowed"
    assert seeded.query(ArchitectureProject).count() == 0


def test_save_creates_versions_and_skips_identical_ones(client, seeded):
    headers = make_user(client)
    pid = _create(client, headers).json()["id"]
    same = client.put(f"{API}/architectures/{pid}", headers=headers, json={"architecture": GOOD}).json()
    assert same["version_number"] == 1  # nothing changed, no new version
    changed = {**GOOD, "nodes": GOOD["nodes"] + [node("x", "cache")]}
    v2 = client.put(f"{API}/architectures/{pid}", headers=headers, json={"title": "Renamed", "architecture": changed}).json()
    assert (v2["version_number"], v2["title"]) == (2, "Renamed")
    assert len(v2["architecture"]["nodes"]) == 4
    assert [i["code"] for i in v2["issues"]] == ["disconnected_node"]  # saved, with guidance
    assert seeded.query(ArchitectureVersion).count() == 2


def test_save_rejects_structurally_invalid_graphs_and_keeps_the_last_good_version(client, seeded):
    headers = make_user(client)
    pid = _create(client, headers).json()["id"]
    bad = {**GOOD, "nodes": [node("c", "browser"), node("s", "api_server", {"capacity_rps": -5})]}
    r = client.put(f"{API}/architectures/{pid}", headers=headers, json={"architecture": bad})
    assert r.status_code == 422 and r.json()["detail"]["issues"][0]["code"] == "invalid_config"
    assert client.get(f"{API}/architectures/{pid}", headers=headers).json()["version_number"] == 1
    assert client.put(f"{API}/architectures/{pid}", headers=headers, json={"title": "no graph"}).status_code == 422


def test_validate_endpoint_reports_issues_and_mission_checks(client, seeded):
    headers = make_user(client)
    mission_id = seeded.query(Mission).filter_by(slug="build-first-app").one().id
    ok = client.post(f"{API}/architectures/validate", headers=headers, json={"architecture": GOOD, "mission_id": mission_id}).json()
    assert ok["valid"] and all(c["met"] for c in ok["mission_checks"]) and len(ok["mission_checks"]) == 4
    partial = {**GOOD, "nodes": GOOD["nodes"][:2], "edges": GOOD["edges"][:1]}
    r = client.post(f"{API}/architectures/validate", headers=headers, json={"architecture": partial, "mission_id": mission_id}).json()
    assert r["valid"] and {c["rule"]: c["met"] for c in r["mission_checks"]}["has_database"] is False
    broken = {**GOOD, "edges": [{"id": "e", "source": "s", "target": "s"}]}
    r = client.post(f"{API}/architectures/validate", headers=headers, json={"architecture": broken}).json()
    assert r["valid"] is False and r["issues"][0]["code"] == "self_loop"
    assert client.post(f"{API}/architectures/validate", headers=headers, json={"architecture": {"nodes": []}}).status_code == 422


def test_project_mission_checks_follow_the_saved_graph(client, seeded):
    headers = make_user(client)
    mission_id = seeded.query(Mission).filter_by(slug="build-first-app").one().id
    body = _create(client, headers, mission_id=mission_id).json()
    assert all(c["met"] for c in body["mission_checks"])


def test_projects_are_private_to_their_owner(client, seeded):
    ana, bia = make_user(client, "ana"), make_user(client, "bia")
    pid = _create(client, ana).json()["id"]
    assert client.get(f"{API}/architectures", headers=bia).json() == []
    assert client.get(f"{API}/architectures/{pid}", headers=bia).status_code == 404
    assert client.put(f"{API}/architectures/{pid}", headers=bia, json={"architecture": GOOD}).status_code == 404
    assert client.delete(f"{API}/architectures/{pid}", headers=bia).status_code == 404
    assert client.get(f"{API}/architectures/{pid}", headers=ana).status_code == 200  # untouched


def test_delete_removes_project_and_versions(client, seeded):
    headers = make_user(client)
    pid = _create(client, headers).json()["id"]
    assert client.delete(f"{API}/architectures/{pid}", headers=headers).status_code == 204
    assert client.get(f"{API}/architectures/{pid}", headers=headers).status_code == 404
    assert seeded.query(ArchitectureVersion).count() == 0


def test_project_limit_and_pagination_bounds(client, seeded):
    headers = make_user(client)
    for i in range(20):
        assert client.post(f"{API}/architectures", headers=headers, json={"title": f"p{i}"}).status_code == 201
    r = client.post(f"{API}/architectures", headers=headers, json={"title": "one too many"})
    assert r.status_code == 409 and r.json()["detail"] == {"code": "project_limit_reached"}
    assert len(client.get(f"{API}/architectures?limit=5", headers=headers).json()) == 5
    assert client.get(f"{API}/architectures?limit=500", headers=headers).status_code == 422


def test_corrupted_stored_graph_returns_generic_500(client, seeded):
    headers = make_user(client)
    pid = _create(client, headers).json()["id"]
    seeded.query(ArchitectureVersion).update({"architecture": {"schema_version": "9", "nodes": "<script>"}})
    seeded.commit()
    r = client.get(f"{API}/architectures/{pid}", headers=headers)
    assert r.status_code == 500 and "script" not in r.text


def test_creating_a_project_unlocks_the_architecture_builder_achievement(client, seeded):
    headers = make_user(client)

    def unlocked():
        return {a["code"] for a in client.get(f"{API}/profile/achievements", headers=headers).json() if a["unlocked"]}

    assert "architecture_builder" not in unlocked()
    _create(client, headers)
    assert "architecture_builder" in unlocked()
