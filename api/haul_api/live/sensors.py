"""Site feeds at one minute of the replayed shift: synthetic raw messages parsed through the adapters.

GPS (1 Hz, the last ``WINDOW_MIN`` minutes), CCTV queue counts, fuel telemetry and weighbridge tickets
are generated from the simulated shift in the raw shapes a site would send, parsed by the same
adapters a real feed would use, and fed to congestion detection. The report is memoised per half
minute of shift time, so every client polling at once shares one computation.
"""

from __future__ import annotations

from typing import Any

from haul_core.sensors.adapters import parse_fuel, parse_gps, parse_queue_count, parse_weighbridge_line
from haul_core.sensors.congestion import (
    JAM_RATIO,
    QUEUE_CONFIRM,
    WATCH_RATIO,
    CongestionAlert,
    camera_roads,
    detect_congestion,
    in_service_zone,
    match_roads,
    road_segments,
)
from haul_core.sensors.models import GpsFix
from haul_core.sensors.synthetic import (
    GPS_NOISE_M,
    fuel_messages,
    gps_messages,
    queue_messages,
    weighbridge_lines,
)

from .replay import LiveReplay

WINDOW_MIN = 2.0
GPS_RATE_HZ = 1.0
SLICES_PER_MIN = 2
LOW_FUEL_PCT = 25.0
LATEST_TICKETS = 8
MEMO_NAME = "sensors"


def _latest_fixes(fixes: list[GpsFix], replay: LiveReplay) -> list[dict[str, Any]]:
    latest: dict[str, GpsFix] = {}
    for fix in fixes:
        latest[fix.truck_id] = fix
    segments = road_segments(replay.network)
    rows = []
    for truck_id in sorted(latest):
        fix = latest[truck_id]
        served = in_service_zone(fix, replay.network)
        roads = () if served else match_roads(fix, replay.network, segments)
        rows.append(
            {
                "truck_id": truck_id,
                "x": fix.x,
                "y": fix.y,
                "speed_kmh": fix.speed_kmh,
                "heading_deg": fix.heading_deg,
                "road_id": roads[0] if roads else None,
                "in_service_zone": served,
            }
        )
    return rows


def _alert_row(alert: CongestionAlert, replay: LiveReplay) -> dict[str, Any]:
    return {
        "road_id": alert.road_id,
        "road_name": replay.network.road(alert.road_id).name,
        "single_lane": replay.network.road(alert.road_id).single_lane,
        "mean_speed_kmh": alert.mean_speed_kmh,
        "free_speed_kmh": alert.free_speed_kmh,
        "speed_ratio": alert.speed_ratio,
        "trucks": alert.trucks,
        "stopped_trucks": alert.stopped_trucks,
        "queue_trucks": alert.queue_trucks,
        "camera_id": alert.camera_id,
        "level": alert.level.value,
    }


def _build(replay: LiveReplay, minute: float, seed: int) -> dict[str, Any]:
    result, lines = replay.result, replay.timelines
    start = max(0.0, minute - WINDOW_MIN)
    raw_gps = gps_messages(result, start, minute, rate_hz=GPS_RATE_HZ, seed=seed, lines=lines)
    fixes = [parse_gps(message) for message in raw_gps]
    counts = [parse_queue_count(message) for message in queue_messages(result, minute, seed=seed, lines=lines)]
    tank = replay.scenario.fleet.tank_l
    fuel = sorted(
        (parse_fuel(message, tank) for message in fuel_messages(result, minute, lines=lines)),
        key=lambda reading: reading.percent,
    )
    tickets = [parse_weighbridge_line(line) for line in weighbridge_lines(result, until_min=minute)]
    alerts = detect_congestion(fixes, counts, replay.network, camera_roads(replay.network, counts))
    return {
        "time_min": round(minute, 3),
        "synthetic": True,
        "window_min": WINDOW_MIN,
        "gps": {
            "rate_hz": GPS_RATE_HZ,
            "noise_m": GPS_NOISE_M,
            "fixes": len(fixes),
            "trucks_reporting": len({fix.truck_id for fix in fixes}),
            "latest": _latest_fixes(fixes, replay),
        },
        "cctv": [count.model_dump(mode="json") for count in counts],
        "fuel": {
            "trucks_reporting": len(fuel),
            "low_threshold_pct": LOW_FUEL_PCT,
            "low": sum(1 for reading in fuel if reading.percent < LOW_FUEL_PCT),
            "readings": [
                {"truck_id": r.truck_id, "percent": round(r.percent, 1), "litres": round(r.litres)} for r in fuel
            ],
        },
        "weighbridge": {
            "tickets": len(tickets),
            "latest": [ticket.model_dump(mode="json") for ticket in reversed(tickets[-LATEST_TICKETS:])],
        },
        "congestion": [_alert_row(alert, replay) for alert in alerts],
        "thresholds": {"watch_ratio": WATCH_RATIO, "jam_ratio": JAM_RATIO, "queue_confirm": QUEUE_CONFIRM},
    }


def sensor_report(replay: LiveReplay, minute: float) -> dict[str, Any]:
    key = int(minute * SLICES_PER_MIN)
    return replay.memo(MEMO_NAME, key, lambda: _build(replay, key / SLICES_PER_MIN, key))
