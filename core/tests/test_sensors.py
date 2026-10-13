from __future__ import annotations

import math

import numpy as np
import pytest
from haul_core.network.graph import RoadNetwork
from haul_core.scenario.demo_pit import demo_scenario
from haul_core.sensors.adapters import (
    SensorMessageError,
    parse_fuel,
    parse_gps,
    parse_queue_count,
    parse_weighbridge_line,
)
from haul_core.sensors.models import CameraKind, PayloadRecord
from haul_core.sensors.synthetic import fuel_messages, gps_messages, queue_messages, weighbridge_lines
from haul_core.sensors.vision import TRUCK_LABEL, Detection, VisionQueueCounter
from haul_core.sim.config import Policy, SimConfig
from haul_core.sim.engine import run_shift
from haul_core.sim.positions import timelines

SCENARIO = demo_scenario()
NETWORK = RoadNetwork(SCENARIO.nodes, SCENARIO.roads)


@pytest.fixture(scope="module")
def result():
    return run_shift(SCENARIO, SimConfig(policy=Policy.DYNAMIC_FUEL_RAMP, seed=3, shift_hours=1.0), NETWORK)


def test_gps_message_parses_and_rejects_garbage():
    fix = parse_gps({"unit": "DT-101", "t": 1.5, "e": 100.0, "n": 200.0, "spd": 24.0, "hdg": 90.0})
    assert fix.truck_id == "DT-101"
    with pytest.raises(SensorMessageError):
        parse_gps({"unit": "DT-101", "t": 1.5})
    with pytest.raises(SensorMessageError):
        parse_gps({"unit": "DT-101", "t": 1.5, "e": 1, "n": 2, "spd": 400, "hdg": 0})


def test_weighbridge_line_derives_net_weight():
    record = parse_weighbridge_line("WB-00001,DT-101,12.50,160.40,70.00,weighbridge")
    assert record.net_t == pytest.approx(90.4)
    with pytest.raises(SensorMessageError):
        parse_weighbridge_line("WB-00001,DT-101,12.50")
    with pytest.raises(SensorMessageError):
        parse_weighbridge_line("WB-00001,DT-101,12.50,heavy,70.00,weighbridge")


def test_payload_record_refuses_an_inconsistent_net_weight():
    with pytest.raises(ValueError, match="gross minus tare"):
        PayloadRecord(ticket_id="X", truck_id="T", time_min=1, gross_t=160, tare_t=70, net_t=80, source="onboard")


def test_synthetic_gps_runs_at_one_hertz_close_to_the_true_track(result):
    messages = list(gps_messages(result, 30.0, 32.0, truck_ids=["DT-101", "DT-102"], seed=1))
    assert len(messages) == 2 * 120
    fixes = [parse_gps(message) for message in messages]
    lines = timelines(result.trace.legs, result.network)
    for fix in fixes[::17]:
        truth = lines[fix.truck_id].position(fix.time_min, SCENARIO.go_line)
        assert math.dist((fix.x, fix.y), (truth.x, truth.y)) < 15.0
    assert max(fix.speed_kmh for fix in fixes) < 60.0


def test_synthetic_cctv_covers_faces_fuel_bay_and_intersections(result):
    counts = [parse_queue_count(message) for message in queue_messages(result, 40.0)]
    kinds = {count.kind for count in counts}
    assert kinds == {CameraKind.EXCAVATOR_QUEUE, CameraKind.FUEL_BAY, CameraKind.INTERSECTION}
    assert {c.location_id for c in counts if c.kind == CameraKind.EXCAVATOR_QUEUE} == {
        "EX-01",
        "EX-02",
        "EX-03",
        "EX-04",
    }
    assert all(count.trucks >= 0 for count in counts)


def test_weighbridge_and_fuel_feeds_round_trip(result):
    records = [parse_weighbridge_line(line) for line in weighbridge_lines(result)]
    assert sum(r.net_t for r in records) == pytest.approx(sum(load.net_t for load in result.trace.loads), abs=0.1)
    early = [parse_weighbridge_line(line) for line in weighbridge_lines(result, until_min=30.0)]
    assert 0 < len(early) < len(records)
    assert all(record.time_min <= 30.0 for record in early)
    lines = timelines(result.trace.legs, result.network)
    readings = [parse_fuel(message, SCENARIO.fleet.tank_l) for message in fuel_messages(result, 45.0, lines=lines)]
    assert len(readings) == SCENARIO.fleet.count
    assert all(0 <= reading.percent <= 100 for reading in readings)


class FakeDetector:
    def __init__(self, detections: list[Detection]) -> None:
        self.detections = detections

    def detect(self, frame: np.ndarray) -> list[Detection]:
        return self.detections


def test_vision_counter_counts_confident_trucks_standing_in_the_zone():
    zone = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]
    detections = [
        Detection(10, 10, 30, 50, 0.9, TRUCK_LABEL),
        Detection(40, 20, 60, 90, 0.7, TRUCK_LABEL),
        Detection(150, 10, 170, 50, 0.9, TRUCK_LABEL),
        Detection(10, 10, 30, 50, 0.3, TRUCK_LABEL),
        Detection(10, 10, 30, 50, 0.9, "light_vehicle"),
    ]
    counter = VisionQueueCounter(FakeDetector(detections), zone)
    assert counter.count(np.zeros((8, 8, 3), dtype=np.uint8)) == 2
