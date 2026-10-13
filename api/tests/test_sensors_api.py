from __future__ import annotations

import pytest
from api_fixtures import REPLAY_MINUTE, make_app, shared_services
from fastapi.testclient import TestClient
from haul_api.live.sensors import WINDOW_MIN, sensor_report


@pytest.fixture(scope="module")
def client():
    with TestClient(make_app()) as test_client:
        yield test_client


def test_site_feeds_are_parsed_through_the_adapters(client):
    body = client.get("/api/sensors").json()
    assert body["synthetic"] is True
    assert body["time_min"] == REPLAY_MINUTE
    assert body["gps"]["fixes"] == 24 * int(WINDOW_MIN * 60)
    assert body["gps"]["trucks_reporting"] == 24
    assert len(body["gps"]["latest"]) == 24
    kinds = {camera["kind"] for camera in body["cctv"]}
    assert kinds == {"excavator_queue", "fuel_bay", "intersection"}
    assert body["fuel"]["trucks_reporting"] == 24
    percents = [reading["percent"] for reading in body["fuel"]["readings"]]
    assert percents == sorted(percents)
    latest = body["weighbridge"]["latest"]
    assert 0 < len(latest) <= 8
    assert all(ticket["time_min"] <= REPLAY_MINUTE for ticket in latest)
    assert all(abs(t["gross_t"] - t["tare_t"] - t["net_t"]) < 0.05 for t in latest)


def test_congestion_alerts_name_the_road_and_the_evidence(client):
    body = client.get("/api/sensors").json()
    assert body["thresholds"] == {"watch_ratio": 0.6, "jam_ratio": 0.35, "queue_confirm": 3}
    alerts = body["congestion"]
    for alert in alerts:
        assert alert["level"] in ("watch", "congested")
        assert alert["mean_speed_kmh"] < 0.6 * alert["free_speed_kmh"]
        assert alert["road_name"]


def test_the_report_is_shared_within_half_a_minute():
    replay = shared_services().replay
    first = sensor_report(replay, REPLAY_MINUTE + 0.1)
    assert sensor_report(replay, REPLAY_MINUTE + 0.4) is first
    assert sensor_report(replay, REPLAY_MINUTE + 0.6) is not first


def test_trucks_carry_their_synthetic_operator(client):
    trucks = client.get("/api/live/state").json()["trucks"]
    names = [truck["operator_name"] for truck in trucks]
    assert all(names)
    assert len(set(names)) == len(names)
