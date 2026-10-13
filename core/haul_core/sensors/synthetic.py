"""Synthetic sensor feeds generated from a simulated shift, in the raw shapes the adapters parse.

GPS fixes come at 1 Hz with metre-scale noise, CCTV queue counts carry occasional miscounts, the
weighbridge and the on-board payload systems print one ticket per load, and fuel telemetry reports
each truck's level. All of it is synthetic. Callers that generate feeds repeatedly pass the truck
timelines they already built, so a feed does not rebuild them from the trace every time.
"""

from __future__ import annotations

import math
from collections.abc import Iterator, Mapping, Sequence
from typing import Any

import numpy as np

from ..network.model import NodeKind
from ..sim.engine import SimResult
from ..sim.positions import TruckTimeline, timelines
from .models import CameraKind

GPS_NOISE_M = 3.0
MISCOUNT_PROBABILITY = 0.08
INTERSECTION_RADIUS_M = 150.0
METRES_PER_MIN_TO_KMH = 0.06

Timelines = Mapping[str, TruckTimeline]


def _lines(result: SimResult, lines: Timelines | None) -> Timelines:
    return lines if lines is not None else timelines(result.trace.legs, result.network)


def _speed_kmh(timeline: TruckTimeline, time_min: float, step_min: float, start_node: str) -> float:
    now = timeline.position(time_min, start_node)
    before = timeline.position(max(0.0, time_min - step_min), start_node)
    return math.dist((now.x, now.y), (before.x, before.y)) / step_min * METRES_PER_MIN_TO_KMH


def gps_messages(
    result: SimResult,
    start_min: float,
    end_min: float,
    rate_hz: float = 1.0,
    noise_m: float = GPS_NOISE_M,
    seed: int = 0,
    truck_ids: Sequence[str] | None = None,
    lines: Timelines | None = None,
) -> Iterator[dict[str, Any]]:
    built = _lines(result, lines)
    chosen = [built[t] for t in (truck_ids or list(built)) if t in built]
    rng = np.random.default_rng(seed)
    step = 1.0 / (60.0 * rate_hz)
    go_line = result.scenario.go_line
    ticks = round((end_min - start_min) / step)
    for tick in range(ticks):
        time_min = start_min + tick * step
        for timeline in chosen:
            here = timeline.position(time_min, go_line)
            yield {
                "unit": timeline.truck_id,
                "t": round(time_min, 4),
                "e": round(here.x + float(rng.normal(0, noise_m)), 2),
                "n": round(here.y + float(rng.normal(0, noise_m)), 2),
                "spd": round(_speed_kmh(timeline, time_min, step, go_line), 1),
                "hdg": round(here.heading_deg % 360, 1),
            }


def _noisy(count: int, rng: np.random.Generator) -> int:
    if rng.random() < MISCOUNT_PROBABILITY:
        return max(0, count + int(rng.choice([-1, 1])))
    return count


def queue_messages(
    result: SimResult, time_min: float, seed: int = 0, lines: Timelines | None = None
) -> list[dict[str, Any]]:
    rng = np.random.default_rng([seed, int(time_min * 60)])
    samples = result.trace.samples
    sample = samples[min(len(samples) - 1, max(0, int(time_min)))]
    messages: list[dict[str, Any]] = []
    for excavator_id, count in sample.excavator_queue.items():
        messages.append(
            _count(f"CAM-{excavator_id}", excavator_id, CameraKind.EXCAVATOR_QUEUE, time_min, _noisy(count, rng), rng)
        )
    fuel = result.scenario.fuel_bay.node
    messages.append(_count(f"CAM-{fuel}", fuel, CameraKind.FUEL_BAY, time_min, _noisy(sample.fuel_queue, rng), rng))
    positions = [line.position(time_min, result.scenario.go_line) for line in _lines(result, lines).values()]
    for node in result.network.nodes_of(NodeKind.JUNCTION):
        near = sum(1 for p in positions if math.dist((p.x, p.y), (node.x, node.y)) <= INTERSECTION_RADIUS_M)
        messages.append(_count(f"CAM-{node.id}", node.id, CameraKind.INTERSECTION, time_min, _noisy(near, rng), rng))
    return messages


def _count(
    camera: str, zone: str, kind: CameraKind, time_min: float, count: int, rng: np.random.Generator
) -> dict[str, Any]:
    return {
        "cam": camera,
        "zone": zone,
        "kind": kind.value,
        "t": round(time_min, 3),
        "count": count,
        "conf": round(float(rng.uniform(0.8, 0.98)), 2),
    }


def weighbridge_lines(result: SimResult, until_min: float | None = None) -> list[str]:
    tare = result.scenario.fleet.tare_t
    return [
        f"{load.ticket_id},{load.truck_id},{load.dumped_at:.2f},{tare + load.net_t:.2f},{tare:.2f},{load.source.value}"
        for load in result.trace.loads
        if until_min is None or load.dumped_at <= until_min
    ]


def fuel_messages(result: SimResult, time_min: float, lines: Timelines | None = None) -> list[dict[str, Any]]:
    go_line = result.scenario.go_line
    return [
        {"unit": truck, "t": round(time_min, 3), "lvl": round(line.position(time_min, go_line).fuel_l, 1)}
        for truck, line in _lines(result, lines).items()
    ]
