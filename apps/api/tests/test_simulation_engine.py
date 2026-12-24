"""Pure engine tests. Expected values are worked out by hand in the comments."""
import pytest

from app.modules.architecture.graph import ArchitectureGraph
from app.modules.simulation import domain as d
from app.modules.simulation.engine import input_hash, normalize_architecture, resolve_failures, simulate


def build(nodes, edges, positions=None):
    return ArchitectureGraph.model_validate({
        "schema_version": "1.0",
        "nodes": [{"id": i, "type": t, "position": (positions or {}).get(i, {"x": 0, "y": 0}), "config": c} for i, t, c in nodes],
        "edges": [{"id": f"e{k}", "source": s, "target": t} for k, (s, t) in enumerate(edges)],
    })


def run(graph, rps, failures=(), ):
    arch = normalize_architecture(graph)
    failed = resolve_failures(arch, list(failures))
    return simulate(arch, {"requests_per_second": rps}, failed)


def comp(result, id):
    return next(c for c in result["components"] if c["id"] == id)


BASIC = build(
    [("c", "browser", {}), ("s", "api_server", {"capacity_rps": 1000}), ("db", "sql_database", {"capacity_qps": 500})],
    [("c", "s"), ("s", "db")],
)


def test_normal_traffic_is_fully_served():
    r = run(BASIC, 300)
    assert r["metrics"]["success_rate"] == 1.0 and r["outcome"] == "healthy"
    assert comp(r, "s")["utilization"] == 0.3 and comp(r, "db")["utilization"] == 0.6
    assert r["bottlenecks"] == []
    assert [x["code"] for x in r["recommendations"]] == ["design_handles_load"]


def test_overloaded_server_limits_throughput_and_is_the_primary_bottleneck():
    r = run(BASIC, 3000)
    # server serves 1000 of 3000; the database gets 1000 queries but handles 500 -> 500 succeed
    assert r["metrics"]["successful_rps"] == 500 and r["metrics"]["success_rate"] == 0.167
    assert r["outcome"] == "failing"
    assert comp(r, "s")["dropped_rps"] == 2000 and comp(r, "db")["dropped_rps"] == 500
    primary = [b for b in r["bottlenecks"] if b["primary"]]
    assert [b["component_id"] for b in primary] == ["s"]  # the server loses the most traffic
    assert primary[0]["loss_cause"] == "capacity" and primary[0]["utilization"] == 3.0


def test_cache_reduces_database_load():
    g = build(
        [("c", "browser", {}), ("s", "api_server", {"capacity_rps": 1000}), ("k", "cache", {"hit_ratio": 0.8, "capacity_rps": 5000}),
         ("db", "sql_database", {"capacity_qps": 500})],
        [("c", "s"), ("s", "k"), ("s", "db")],
    )
    r = run(g, 1000)
    # 80% hits -> only 200 queries reach the database (capacity 500): everything succeeds
    assert r["metrics"]["database_queries_per_second"] == 200 and r["metrics"]["success_rate"] == 1.0
    assert r["metrics"]["cache_hit_fraction"] == 0.8
    without = run(BASIC, 1000)  # same load, no cache: 1000 queries vs capacity 500
    assert without["metrics"]["success_rate"] == 0.5


def test_cache_over_capacity_bypasses_to_the_database():
    g = build(
        [("c", "browser", {}), ("s", "api_server", {"capacity_rps": 1000}), ("k", "cache", {"hit_ratio": 1, "capacity_rps": 500}),
         ("db", "sql_database", {"capacity_qps": 10000})],
        [("c", "s"), ("s", "k"), ("s", "db")],
    )
    r = run(g, 1000)
    # the cache can look up only 500 of 1000 requests (all hits); the other 500 go to the database
    assert comp(r, "k")["status"] == "overloaded" and r["metrics"]["database_queries_per_second"] == 500
    assert r["metrics"]["success_rate"] == 1.0  # bypassed requests are not lost


def test_load_balancer_spreads_traffic_across_servers():
    g = build(
        [("c", "browser", {}), ("lb", "load_balancer", {"capacity_rps": 10000}), ("a", "api_server", {"capacity_rps": 1000}),
         ("b", "api_server", {"capacity_rps": 1000}), ("db", "sql_database", {"capacity_qps": 5000})],
        [("c", "lb"), ("lb", "a"), ("lb", "b"), ("a", "db"), ("b", "db")],
    )
    r = run(g, 1500)
    assert comp(r, "a")["offered_rps"] == 750 and comp(r, "b")["offered_rps"] == 750
    assert r["metrics"]["success_rate"] == 1.0
    assert run(build([("c", "browser", {}), ("a", "api_server", {"capacity_rps": 1000}), ("db", "sql_database", {})],
                     [("c", "a"), ("a", "db")]), 1500)["metrics"]["success_rate"] < 1.0  # a single server cannot


def test_balancer_skips_a_failed_server_but_capacity_shrinks():
    g = build(
        [("c", "browser", {}), ("lb", "load_balancer", {"capacity_rps": 10000}), ("a", "api_server", {"capacity_rps": 1000}),
         ("b", "api_server", {"capacity_rps": 1000}), ("db", "sql_database", {"capacity_qps": 5000})],
        [("c", "lb"), ("lb", "a"), ("lb", "b"), ("a", "db"), ("b", "db")],
    )
    failure = [{"component_types": ["api_server"], "count": 1}]
    r = run(g, 1500, failure)  # server "a" fails; "b" receives all 1500 but serves only 1000
    assert r["failed_components"] == ["a"] and comp(r, "b")["offered_rps"] == 1500
    assert r["metrics"]["successful_rps"] == 1000
    assert run(g, 800, failure)["metrics"]["success_rate"] == 1.0  # redundancy absorbs a failure at lower load


def test_redundancy_absorbing_a_failure_is_reported_as_good_design():
    g = build(
        [("c", "browser", {}), ("lb", "load_balancer", {"capacity_rps": 10000}), ("a", "api_server", {"capacity_rps": 1000}),
         ("b", "api_server", {"capacity_rps": 1000}), ("db", "sql_database", {"capacity_qps": 5000})],
        [("c", "lb"), ("lb", "a"), ("lb", "b"), ("a", "db"), ("b", "db")],
    )
    r = run(g, 300, [{"component_types": ["api_server"], "count": 1}])
    assert r["metrics"]["success_rate"] == 1.0
    assert [x["code"] for x in r["recommendations"]] == ["failure_absorbed"]
    assert r["recommendations"][0]["params"] == {"failed_components": ["a"]}


def test_single_server_failure_is_a_single_point_of_failure():
    r = run(BASIC, 300, [{"component_types": ["api_server", "server"], "count": 1}])
    assert r["metrics"]["success_rate"] == 0 and r["outcome"] == "failing"
    assert comp(r, "s")["status"] == "failed"
    assert any(x["code"] == "single_point_of_failure" and x["params"]["component_id"] == "s" for x in r["recommendations"])


def test_without_a_balancer_a_failed_server_still_receives_its_share():
    g = build(
        [("c", "browser", {}), ("a", "api_server", {"capacity_rps": 1000}), ("b", "api_server", {"capacity_rps": 1000})],
        [("c", "a"), ("c", "b")],
    )
    r = run(g, 1000, [{"component_types": ["api_server"], "count": 1}])
    assert r["metrics"]["successful_rps"] == 500  # clients split traffic; nothing steers it away from "a"


def test_database_failure_still_serves_cache_hits():
    g = build(
        [("c", "browser", {}), ("s", "api_server", {"capacity_rps": 1000}), ("k", "cache", {"hit_ratio": 0.8, "capacity_rps": 5000}),
         ("db", "sql_database", {})],
        [("c", "s"), ("s", "k"), ("s", "db")],
    )
    r = run(g, 300, [{"component_types": ["sql_database"], "count": 1}])
    assert r["metrics"]["successful_rps"] == 240  # only the 80% answered from the cache
    assert comp(r, "db")["status"] == "failed"


def test_cache_failure_shifts_all_load_to_the_database():
    g = build(
        [("c", "browser", {}), ("s", "api_server", {"capacity_rps": 1000}), ("k", "cache", {"hit_ratio": 0.9, "capacity_rps": 5000}),
         ("db", "sql_database", {"capacity_qps": 500})],
        [("c", "s"), ("s", "k"), ("s", "db")],
    )
    ok = run(g, 1000)
    r = run(g, 1000, [{"component_types": ["cache"], "count": 1}])
    assert ok["metrics"]["success_rate"] == 1.0
    assert r["metrics"]["database_queries_per_second"] == 1000 and r["metrics"]["success_rate"] == 0.5


def test_chained_servers_forward_requests_and_the_last_one_reads_the_database():
    g = build(
        [("c", "browser", {}), ("front", "api_server", {"capacity_rps": 800}), ("back", "server", {"capacity_rps": 2000}),
         ("db", "sql_database", {"capacity_qps": 5000})],
        [("c", "front"), ("front", "back"), ("back", "db")],
    )
    r = run(g, 1000)
    assert comp(r, "back")["offered_rps"] == 800 and r["metrics"]["successful_rps"] == 800


def test_no_client_or_no_route_means_no_successful_traffic():
    no_client = build([("s", "api_server", {}), ("db", "sql_database", {})], [("s", "db")])
    r = run(no_client, 100)
    assert r["metrics"]["success_rate"] == 0 and r["bottlenecks"][0]["kind"] == "no_traffic_source"
    assert any(x["code"] == "add_client" for x in r["recommendations"])
    lonely = build([("c", "browser", {})], [])
    assert run(lonely, 100)["metrics"]["success_rate"] == 0


def test_visual_only_components_carry_no_load_and_do_not_change_results():
    g = build(
        [("c", "browser", {}), ("s", "api_server", {"capacity_rps": 1000}), ("db", "sql_database", {"capacity_qps": 500}),
         ("q", "message_queue", {}), ("w", "background_worker", {})],
        [("c", "s"), ("s", "db"), ("s", "q"), ("q", "w")],
    )
    r = run(g, 3000)
    base = run(BASIC, 3000)
    assert r["metrics"] == base["metrics"]
    assert r["ignored_components"] == ["q", "w"] and comp(r, "q")["status"] == "ignored"


def test_cycles_are_rejected_with_a_clear_code():
    g = build([("c", "browser", {}), ("a", "api_server", {}), ("b", "api_server", {})], [("c", "a"), ("a", "b"), ("b", "a")])
    with pytest.raises(d.SimulationInputError) as exc:
        run(g, 100)
    assert exc.value.code == "cycle_not_supported"


# ---- reproducibility ----
def test_same_input_gives_identical_results_and_hash():
    a1, a2 = normalize_architecture(BASIC), normalize_architecture(BASIC)
    s = {"requests_per_second": 3000}
    assert simulate(a1, s, []) == simulate(a2, s, [])
    assert input_hash(a1, s) == input_hash(a2, s)


def test_layout_and_declaration_order_do_not_change_the_result():
    moved = build(
        [("db", "sql_database", {"capacity_qps": 500}), ("s", "api_server", {"capacity_rps": 1000}), ("c", "browser", {})],
        [("s", "db"), ("c", "s")],
        positions={"c": {"x": 900, "y": -5}, "s": {"x": 1, "y": 1}, "db": {"x": 50, "y": 70}},
    )
    a, b = normalize_architecture(BASIC), normalize_architecture(moved)
    assert a == b and input_hash(a, {"x": 1}) == input_hash(b, {"x": 1})
    assert simulate(a, {"requests_per_second": 777}, []) == simulate(b, {"requests_per_second": 777}, [])


def test_defaults_are_filled_in_so_omitted_config_is_explicit():
    g = build([("c", "browser", {}), ("s", "api_server", {}), ("db", "sql_database", {})], [("c", "s"), ("s", "db")])
    arch = normalize_architecture(g)
    assert {n["id"]: n["config"] for n in arch["nodes"]}["s"] == {"capacity_rps": 1000}
    assert input_hash(arch, {"requests_per_second": 1}) != input_hash(arch, {"requests_per_second": 2})


def test_result_records_engine_version_and_assumptions():
    r = run(BASIC, 100)
    assert r["engine_version"] == d.ENGINE_VERSION == "1.0.0"
    assert "not_a_benchmark" in r["assumptions"] and "steady_state" in r["assumptions"]


@pytest.mark.parametrize("capacity", [100, 500, 1000, 5000])
def test_more_capacity_never_reduces_successful_traffic(capacity):
    def success(cap):
        g = build([("c", "browser", {}), ("s", "api_server", {"capacity_rps": cap}), ("db", "sql_database", {"capacity_qps": 800})],
                  [("c", "s"), ("s", "db")])
        return run(g, 2000)["metrics"]["successful_rps"]
    assert success(capacity * 2) >= success(capacity)


@pytest.mark.parametrize("rps", [1, 7, 999, 100000])
def test_successful_traffic_never_exceeds_offered_traffic(rps):
    r = run(BASIC, rps)
    assert 0 <= r["metrics"]["successful_rps"] <= r["metrics"]["offered_rps"] == rps
    assert 0 <= r["metrics"]["success_rate"] <= 1
