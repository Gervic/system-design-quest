import pytest
from pydantic import ValidationError

from app.modules.architecture.catalog import COMPONENTS
from app.modules.architecture.contract import SCHEMA_PATH, build_schema, dump
from app.modules.architecture.graph import MAX_EDGES, MAX_NODES, ArchitectureGraph
from app.modules.architecture.mission_rules import check_mission
from app.modules.architecture.validation import has_errors, validate_graph


def node(id, type, config=None, x=0, y=0):
    return {"id": id, "type": type, "position": {"x": x, "y": y}, "config": config or {}}


def edge(id, source, target):
    return {"id": id, "source": source, "target": target}


def graph(nodes=(), edges=()):
    return ArchitectureGraph.model_validate({"schema_version": "1.0", "nodes": list(nodes), "edges": list(edges)})


def codes(g, severity=None):
    return sorted(i.code for i in validate_graph(g) if severity is None or i.severity == severity)


BASIC = dict(
    nodes=[node("c", "browser"), node("s", "api_server", {"capacity_rps": 1500}), node("d", "sql_database")],
    edges=[edge("e1", "c", "s"), edge("e2", "s", "d")],
)


def test_the_prd_example_architecture_is_valid_without_issues():
    assert validate_graph(graph(**BASIC)) == []


def test_empty_architecture_is_a_warning_not_an_error():
    issues = validate_graph(graph())
    assert [(i.code, i.severity) for i in issues] == [("empty_architecture", "warning")]


@pytest.mark.parametrize("bad", [
    {"schema_version": "2.0", "nodes": [], "edges": []},
    {"schema_version": "1.0", "nodes": [], "edges": [], "extra": 1},
    {"schema_version": "1.0", "nodes": [{"id": "bad id!", "type": "browser", "position": {"x": 0, "y": 0}}], "edges": []},
    {"schema_version": "1.0", "nodes": [{"id": "a", "type": "browser", "position": {"x": float("inf"), "y": 0}}], "edges": []},
    {"schema_version": "1.0", "nodes": [{"id": "a", "type": "browser", "position": {"x": 1e9, "y": 0}}], "edges": []},
    {"schema_version": "1.0", "nodes": [{"id": "a", "type": "browser", "position": {"x": 0, "y": 0}, "color": "red"}], "edges": []},
    {"schema_version": "1.0", "nodes": [{"id": "a", "type": "browser", "position": {"x": 0, "y": 0}, "config": {"k": [1]}}], "edges": []},
    {"schema_version": "1.0", "nodes": [node(f"n{i}", "browser") for i in range(MAX_NODES + 1)], "edges": []},
    {"schema_version": "1.0", "nodes": [], "edges": [edge(f"e{i}", "a", "b") for i in range(MAX_EDGES + 1)]},
])
def test_malformed_documents_are_rejected_by_the_contract(bad):
    with pytest.raises(ValidationError):
        ArchitectureGraph.model_validate(bad)


def test_unknown_component_type_and_duplicate_ids():
    g = graph(nodes=[node("a", "teleporter"), node("b", "browser"), node("b", "browser")])
    assert codes(g, "error") == ["duplicate_node_id", "unknown_component_type"]


def test_edge_problems():
    g = graph(
        nodes=[node("c", "browser"), node("s", "server")],
        edges=[edge("e1", "c", "ghost"), edge("e2", "s", "s"), edge("e3", "c", "s"), edge("e3", "c", "s")],
    )
    assert codes(g, "error") == ["duplicate_edge_id", "edge_unknown_node", "self_loop"]
    g = graph(nodes=[node("c", "browser"), node("s", "server")], edges=[edge("e1", "c", "s"), edge("e2", "c", "s")])
    assert codes(g, "error") == ["duplicate_edge"]


@pytest.mark.parametrize("source,target", [
    ("browser", "sql_database"),  # clients must go through an application
    ("sql_database", "api_server"),  # databases have no outgoing connections
    ("api_server", "browser"),  # nothing connects into a client
    ("cache", "sql_database"),
    ("message_queue", "api_server"),
    ("load_balancer", "sql_database"),
])
def test_disallowed_connections(source, target):
    g = graph(nodes=[node("a", source), node("b", target)], edges=[edge("e", "a", "b")])
    issues = [i for i in validate_graph(g) if i.severity == "error"]
    assert [i.code for i in issues] == ["connection_not_allowed"]
    assert issues[0].params == {"source_type": source, "target_type": target}


def test_every_connection_in_the_registry_targets_a_registered_type():
    for component in COMPONENTS.values():
        assert component.connects_to <= set(COMPONENTS), component.type


@pytest.mark.parametrize("config,reason", [
    ({"capacity_rps": 0}, "out_of_range"),
    ({"capacity_rps": 10**9}, "out_of_range"),
    ({"capacity_rps": 1.5}, "wrong_type"),
    ({"capacity_rps": "100"}, "wrong_type"),
    ({"capacity_rps": True}, "wrong_type"),
])
def test_invalid_config_values(config, reason):
    issues = validate_graph(graph(nodes=[node("s", "api_server", config)]))
    assert [(i.code, i.params) for i in issues if i.severity == "error"] == [
        ("invalid_config", {"field": "capacity_rps", "reason": reason})
    ]


def test_unknown_config_field_and_enum_and_float_ranges():
    assert codes(graph(nodes=[node("s", "api_server", {"color": "red"})]), "error") == ["unknown_config_field"]
    assert codes(graph(nodes=[node("l", "load_balancer", {"algorithm": "random"})]), "error") == ["invalid_config"]
    assert codes(graph(nodes=[node("l", "load_balancer", {"algorithm": "least_connections"})]), "error") == []
    assert codes(graph(nodes=[node("c", "cache", {"hit_ratio": 1.5})]), "error") == ["invalid_config"]
    assert codes(graph(nodes=[node("c", "cache", {"hit_ratio": 0})]), "error") == []
    assert codes(graph(nodes=[node("c", "cache", {"hit_ratio": 1})]), "error") == []  # int is fine for float fields


def test_warnings_do_not_block_and_guide_the_learner():
    g = graph(nodes=[node("s", "api_server"), node("d", "sql_database")])
    assert codes(g) == ["disconnected_node", "disconnected_node", "no_client"]
    assert not has_errors(validate_graph(g))
    visual = graph(nodes=[node("c", "browser"), node("q", "message_queue")], edges=[])
    assert "visual_only_component" in codes(visual, "warning")


def test_cycles_are_allowed_but_reported():
    g = graph(
        nodes=[node("c", "browser"), node("a", "api_server"), node("b", "api_server")],
        edges=[edge("e1", "c", "a"), edge("e2", "a", "b"), edge("e3", "b", "a")],
    )
    issues = validate_graph(g)
    assert not has_errors(issues) and "cycle_detected" in [i.code for i in issues]
    assert "cycle_detected" not in codes(graph(**BASIC))


def test_errors_suppress_warnings():
    g = graph(nodes=[node("a", "teleporter"), node("b", "browser")])
    assert {i.severity for i in validate_graph(g)} == {"error"}


# ---- mission rules: requirements, not one reference graph ----
def met(g):
    return {r["rule"]: r["met"] for r in check_mission(g, "build-first-app")}


def test_mission_rules_accept_different_valid_designs():
    assert all(met(graph(**BASIC)).values())
    with_lb = graph(
        nodes=[node("m", "mobile_app"), node("i", "internet"), node("lb", "load_balancer"), node("s", "server"),
               node("d", "sql_database")],
        edges=[edge("1", "m", "i"), edge("2", "i", "lb"), edge("3", "lb", "s"), edge("4", "s", "d")],
    )
    assert all(met(with_lb).values())


def test_mission_rules_detect_missing_pieces():
    no_db = graph(nodes=BASIC["nodes"][:2], edges=BASIC["edges"][:1])
    assert met(no_db) == {"has_client": True, "has_application_server": True, "has_database": False,
                          "client_reaches_database_through_server": False}
    unlinked = graph(nodes=BASIC["nodes"], edges=[edge("e1", "c", "s")])
    assert met(unlinked)["client_reaches_database_through_server"] is False
    assert check_mission(graph(**BASIC), "unknown-mission") == []


# ---- Mission 3 (Handle the Traffic): scale out behind a load balancer ----
def met3(g):
    return {r["rule"]: r["met"] for r in check_mission(g, "handle-traffic")}


def scaled(extra_nodes=(), extra_edges=()):
    return graph(
        nodes=[node("c", "browser"), node("lb", "load_balancer"), node("a1", "api_server"), node("a2", "server"),
               node("d", "sql_database"), *extra_nodes],
        edges=[edge("1", "c", "lb"), edge("2", "lb", "a1"), edge("3", "lb", "a2"), edge("4", "a1", "d"),
               edge("5", "a2", "d"), *extra_edges],
    )


def test_scaling_rules_accept_a_balanced_design_with_any_server_types_or_extras():
    assert all(met3(scaled()).values())
    # More servers, a cache and an internet hop are still a valid way to meet the same requirements.
    richer = scaled(
        extra_nodes=[node("a3", "api_server"), node("i", "internet"), node("ca", "cache")],
        extra_edges=[edge("6", "lb", "a3"), edge("7", "a3", "d"), edge("8", "a1", "ca")],
    )
    assert all(met3(richer).values())


def test_scaling_rules_reject_a_single_server_and_a_missing_balancer():
    one_server = graph(
        nodes=[node("c", "browser"), node("lb", "load_balancer"), node("a1", "api_server"), node("d", "sql_database")],
        edges=[edge("1", "c", "lb"), edge("2", "lb", "a1"), edge("3", "a1", "d")],
    )
    result = met3(one_server)
    assert result["has_two_application_servers"] is False and result["balancer_feeds_two_servers"] is False
    assert result["client_reaches_database_through_balancer"] is True

    no_balancer = graph(
        nodes=[node("c", "browser"), node("a1", "api_server"), node("a2", "api_server"), node("d", "sql_database")],
        edges=[edge("1", "c", "a1"), edge("2", "c", "a2"), edge("3", "a1", "d"), edge("4", "a2", "d")],
    )
    result = met3(no_balancer)
    assert result["has_load_balancer"] is False and result["client_reaches_database_through_balancer"] is False


def test_scaling_rules_need_the_balancer_to_actually_sit_on_the_path():
    # A balancer and two servers exist, but the client bypasses the balancer.
    bypass = graph(
        nodes=[node("c", "browser"), node("lb", "load_balancer"), node("a1", "api_server"), node("a2", "api_server"),
               node("d", "sql_database")],
        edges=[edge("1", "c", "a1"), edge("2", "lb", "a1"), edge("3", "lb", "a2"), edge("4", "a1", "d"),
               edge("5", "a2", "d")],
    )
    result = met3(bypass)
    assert result["balancer_feeds_two_servers"] is True
    assert result["client_reaches_database_through_balancer"] is False
    # Two servers that are not both behind the same balancer do not satisfy "feeds two servers".
    split = graph(
        nodes=[node("c", "browser"), node("lb", "load_balancer"), node("a1", "api_server"), node("a2", "api_server"),
               node("d", "sql_database")],
        edges=[edge("1", "c", "lb"), edge("2", "lb", "a1"), edge("3", "c", "a2"), edge("4", "a1", "d"),
               edge("5", "a2", "d")],
    )
    assert met3(split)["balancer_feeds_two_servers"] is False


# ---- Mission 4 (Make It Faster): put a cache in front of the database ----
def met4(g):
    return {r["rule"]: r["met"] for r in check_mission(g, "make-it-faster")}


def cached(extra_nodes=(), extra_edges=()):
    return graph(
        nodes=[node("c", "browser"), node("s", "api_server"), node("d", "sql_database"), node("ca", "cache"),
               *extra_nodes],
        edges=[edge("1", "c", "s"), edge("2", "s", "d"), edge("3", "s", "ca"), *extra_edges],
    )


def test_cache_rules_accept_different_valid_designs():
    assert all(met4(cached()).values())
    scaled_out = graph(
        nodes=[node("m", "mobile_app"), node("lb", "load_balancer"), node("a1", "server"), node("a2", "api_server"),
               node("d", "sql_database"), node("ca", "cache")],
        edges=[edge("1", "m", "lb"), edge("2", "lb", "a1"), edge("3", "lb", "a2"), edge("4", "a1", "d"),
               edge("5", "a2", "d"), edge("6", "a2", "ca")],
    )
    assert all(met4(scaled_out).values())


def test_cache_rules_detect_a_missing_or_unused_cache():
    no_cache = graph(
        nodes=[node("c", "browser"), node("s", "api_server"), node("d", "sql_database")],
        edges=[edge("1", "c", "s"), edge("2", "s", "d")],
    )
    result = met4(no_cache)
    assert result["has_cache"] is False and result["server_uses_cache_and_database"] is False
    assert result["client_reaches_database_through_server"] is True

    # A cache exists but nothing asks it: not a working design.
    unused = graph(
        nodes=[node("c", "browser"), node("s", "api_server"), node("d", "sql_database"), node("ca", "cache")],
        edges=[edge("1", "c", "s"), edge("2", "s", "d")],
    )
    assert met4(unused)["has_cache"] is True and met4(unused)["server_uses_cache_and_database"] is False

    # The cache is wired to a server that no client can reach.
    orphan = graph(
        nodes=[node("c", "browser"), node("s", "api_server"), node("d", "sql_database"), node("o", "server"),
               node("ca", "cache")],
        edges=[edge("1", "c", "s"), edge("2", "s", "d"), edge("3", "o", "d"), edge("4", "o", "ca")],
    )
    assert met4(orphan)["server_uses_cache_and_database"] is False


# ---- Mission 5 (Never Go Down): redundancy is structural, surviving the failure is simulated ----
def test_redundancy_mission_uses_the_load_balancer_rules_of_scaling():
    rules = {r["rule"] for r in check_mission(scaled(), "never-go-down")}
    assert rules == {r["rule"] for r in check_mission(scaled(), "handle-traffic")}
    assert all(r["met"] for r in check_mission(scaled(), "never-go-down"))
    single = graph(
        nodes=[node("c", "browser"), node("a1", "api_server"), node("d", "sql_database")],
        edges=[edge("1", "c", "a1"), edge("2", "a1", "d")],
    )
    result = {r["rule"]: r["met"] for r in check_mission(single, "never-go-down")}
    assert result["has_load_balancer"] is False and result["has_two_application_servers"] is False


# ---- Mission 1 (How the Internet Works): the route a request takes ----
def met1(g):
    return {r["rule"]: r["met"] for r in check_mission(g, "how-internet-works")}


def route(*pairs, nodes=None):
    nodes = nodes or [node("c", "browser"), node("i", "internet"), node("n", "dns"), node("s", "server")]
    return graph(nodes=nodes, edges=[edge(str(k), a, b) for k, (a, b) in enumerate(pairs)])


def test_internet_rules_accept_the_route_with_either_kind_of_client_and_server():
    assert all(met1(route(("c", "i"), ("i", "n"), ("n", "s"))).values())
    mobile = [node("c", "mobile_app"), node("i", "internet"), node("n", "dns"), node("s", "api_server")]
    assert all(met1(route(("c", "i"), ("i", "n"), ("n", "s"), nodes=mobile)).values())


def test_internet_rules_need_both_stops_on_the_route():
    no_dns = route(("c", "i"), ("i", "s"))
    result = met1(no_dns)
    assert result["has_dns"] is True and result["client_reaches_server_through_internet_and_dns"] is False
    no_internet = route(("c", "n"), ("n", "s"))
    assert met1(no_internet)["client_reaches_server_through_internet_and_dns"] is False
    unlinked = route(("c", "i"), ("i", "n"))
    assert met1(unlinked)["client_reaches_server_through_internet_and_dns"] is False
    missing = graph(nodes=[node("c", "browser"), node("s", "server")], edges=[edge("1", "c", "s")])
    assert (met1(missing)["has_internet"], met1(missing)["has_dns"]) == (False, False)


# ---- published contract stays in sync with the models ----
def test_published_json_schema_matches_the_models():
    assert SCHEMA_PATH.read_text(encoding="utf-8") == dump(build_schema()), (
        "Run `python scripts/export_architecture_schema.py` from apps/api"
    )
    assert build_schema()["$defs"]["Node"]["properties"]["type"]["enum"] == sorted(COMPONENTS)
