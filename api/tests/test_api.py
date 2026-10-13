from __future__ import annotations

import pytest
from api_fixtures import REPLAY_MINUTE, make_app, shared_services
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    with TestClient(make_app()) as test_client:
        yield test_client


def test_health_reports_status_and_version_with_a_request_id(client):
    response = client.get("/health", headers={"X-Request-ID": "trace-0001"})
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["version"] == "0.1.0"
    assert response.headers["X-Request-ID"] == "trace-0001"
    assert len(client.get("/health").headers["X-Request-ID"]) == 32


def test_network_describes_the_pit(client):
    body = client.get("/api/network").json()
    assert {road["id"] for road in body["roads"] if road["single_lane"]} == {"CU-1", "CU-2", "CS-1", "CS-2"}
    assert len(body["excavators"]) == 4
    assert body["bounds"]["max_x"] > body["bounds"]["min_x"]
    assert body["synthetic"] is True


def test_current_plan_explains_itself(client):
    body = client.get("/api/plan").json()
    assert body["total_tph"] > 0
    assert body["routes"]
    assert body["notes"]
    assert body["since_min"] <= REPLAY_MINUTE
    assert body["road_flows"]["RAMP-U"] > 0


def test_what_if_plans_a_smaller_fleet_and_an_outage(client):
    short = client.post("/api/plan/what-if", json={"trucks": 20}).json()
    assert short["truck_bound"] is True
    assert short["marginal_truck_tph"] > 0
    outage = client.post("/api/plan/what-if", json={"trucks": 24, "excavators_down": ["EX-01"]}).json()
    assert outage["shortfalls"]["ROM"] == pytest.approx(1500)


def test_what_if_rejects_bad_input_with_the_error_envelope(client):
    response = client.post("/api/plan/what-if", json={"trucks": 0})
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert error["details"][0]["loc"] == ["body", "trucks"]
    assert error["request_id"] == response.headers["X-Request-ID"]
    unknown = client.post("/api/plan/what-if", json={"trucks": 20, "excavators_down": ["EX-99"]})
    assert unknown.status_code == 422
    assert unknown.json()["error"]["code"] == "unknown_excavator"


def test_live_state_shows_every_truck_on_the_map(client):
    body = client.get("/api/live/state").json()
    bounds = client.get("/api/network").json()["bounds"]
    assert body["time_min"] == REPLAY_MINUTE
    assert len(body["trucks"]) == 24
    assert all(
        bounds["min_x"] <= t["x"] <= bounds["max_x"] and bounds["min_y"] <= t["y"] <= bounds["max_y"]
        for t in body["trucks"]
    )
    assert {e["id"] for e in body["excavators"]} == {"EX-01", "EX-02", "EX-03", "EX-04"}
    assert 0 < len(body["recent_decisions"]) <= 14
    assert all(d["time_min"] <= REPLAY_MINUTE for d in body["recent_decisions"])
    assert body["kpis"]["tonnes_per_hour"] > 0


def test_decisions_list_filters_and_details_carry_candidates(client):
    listing = client.get("/api/decisions", params={"limit": 5, "kind": "assign"}).json()
    times = [item["time_min"] for item in listing["items"]]
    assert len(times) == 5
    assert times == sorted(times, reverse=True)
    assert all(item["kind"] == "assign" and item["reason"] for item in listing["items"])
    detail = client.get(f"/api/decisions/{listing['items'][0]['id']}").json()
    assert detail["candidates"]
    assert {"behind_min", "travel_min", "queue_min", "score"} <= set(detail["candidates"][0])


def test_unknown_or_future_decisions_are_not_found(client):
    response = client.get("/api/decisions/99999999")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "decision_not_found"
    future = shared_services().replay.decisions[-1]
    assert future.time_min > REPLAY_MINUTE
    assert client.get(f"/api/decisions/{future.id}").status_code == 404


def test_kpis_and_payload_reports(client):
    kpis = client.get("/api/kpis").json()
    assert len(kpis["series"]) == int(REPLAY_MINUTE) // 15
    payload = client.get("/api/payload").json()
    assert payload["overall"]["loads"] > 50
    assert sum(b["count"] for b in payload["histogram"]) == payload["overall"]["loads"]
    assert [row["excavator_id"] for row in payload["reconciliation"]] == ["EX-01", "EX-02", "EX-03", "EX-04"]


def test_comparison_is_pending_until_computed(client):
    store = shared_services().comparison
    assert client.get("/api/comparison").json()["status"] in ("pending", "ready")
    store.run_now()
    body = client.get("/api/comparison").json()
    assert body["status"] == "ready"
    assert body["result"]["synthetic"] is True
    assert body["progress"]["done"] == body["progress"]["total"] == 6


def test_websocket_streams_live_frames(client):
    with client.websocket_connect("/ws/live") as socket:
        frame = socket.receive_json()
    assert frame["type"] == "frame"
    assert len(frame["trucks"]) == 24


def test_unknown_paths_and_crashes_use_the_envelope(client, monkeypatch):
    missing = client.get("/api/nothing-here")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "not_found"

    def boom() -> float:
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(shared_services().replay, "now", boom)
    crashed = client.get("/api/live/state")
    assert crashed.status_code == 500
    assert crashed.json()["error"]["code"] == "internal_error"
    assert "secret" not in crashed.text


def test_the_published_ablation_is_served_beside_the_comparison(client):
    body = client.get("/api/comparison/ablation").json()
    assert body["available"] is True
    assert body["result"]["baseline"] == "dynamic"
    assert {d["policy"] for d in body["result"]["differences"]} == {"dynamic_fuel", "dynamic_ramp", "dynamic_fuel_ramp"}
