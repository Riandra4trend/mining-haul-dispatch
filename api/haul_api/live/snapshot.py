"""The live state at one minute of the replayed shift, as JSON-ready rows."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from haul_core.dispatch.model import DecisionKind
from haul_core.sim.trace import Activity, DecisionRecord

from .replay import LiveReplay

RECENT_DECISIONS = 14
SHORT_REASON_CHARS = 160


def decision_summary(record: DecisionRecord) -> dict[str, Any]:
    decision = record.decision
    return {
        "id": record.id,
        "time_min": round(record.time_min, 2),
        "truck_id": decision.truck_id,
        "kind": decision.kind.value,
        "target": decision.target,
        "method": decision.method.value,
        "node": record.node,
        "fuel_pct": round(record.fuel_pct, 1),
        "runner_up": decision.runner_up,
        "batch_size": decision.batch_size,
        "reason": decision.reason,
    }


def decision_detail(record: DecisionRecord) -> dict[str, Any]:
    detail = decision_summary(record)
    detail["candidates"] = [
        {
            "target": c.target,
            "behind_min": round(c.behind_min, 2),
            "travel_min": round(c.travel_min, 2),
            "queue_min": round(c.queue_min, 2),
            "score": round(c.score, 2),
            "rate_tph": round(c.rate_tph, 1),
        }
        for c in record.decision.candidates
    ]
    return detail


def truck_rows(replay: LiveReplay, minute: float) -> list[dict[str, Any]]:
    tank = replay.scenario.fleet.tank_l
    rows = []
    for truck_id, timeline in replay.timelines.items():
        here = timeline.position(minute, replay.scenario.go_line)
        last = replay.last_decision(truck_id, minute)
        rows.append(
            {
                "id": truck_id,
                "operator_name": replay.crew.get(truck_id),
                "x": round(here.x, 1),
                "y": round(here.y, 1),
                "heading": round(here.heading_deg, 1),
                "activity": here.activity.value,
                "loaded": here.loaded,
                "fuel_pct": round(100.0 * here.fuel_l / tank, 1),
                "node": here.node,
                "road_id": here.road_id,
                "target": last.decision.target if last else None,
                "last_decision_id": last.id if last else None,
            }
        )
    return rows


def excavator_rows(replay: LiveReplay, minute: float) -> list[dict[str, Any]]:
    samples = replay.trace.samples
    sample = samples[min(len(samples) - 1, int(minute))]
    plan = replay.plan_at(minute).plan
    hours = max(minute, 1e-9) / 60.0
    loaded: dict[str, float] = defaultdict(float)
    for load in replay.trace.loads:
        if load.loaded_at <= minute:
            loaded[load.excavator_id] += load.net_t
    planned = _planned_tonnes(replay, minute)
    rows = []
    for spec in replay.scenario.excavators:
        rate = plan.rate(spec.id)
        behind = (planned.get(spec.id, 0.0) - loaded[spec.id]) / rate * 60.0 if rate > 0 else None
        rows.append(
            {
                "id": spec.id,
                "name": spec.name,
                "material": spec.material.value,
                "state": sample.excavator_state[spec.id],
                "queue": sample.excavator_queue[spec.id],
                "planned_tph": round(rate, 1),
                "actual_tph": round(loaded[spec.id] / hours, 1),
                "behind_min": None if behind is None else round(behind, 1),
                "dig_rate_tph": spec.dig_rate_tph,
            }
        )
    return rows


def _planned_tonnes(replay: LiveReplay, minute: float) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    plans = replay.trace.plans
    for index, record in enumerate(plans):
        end = plans[index + 1].start_min if index + 1 < len(plans) else replay.result.shift_minutes
        hours = max(0.0, min(end, minute) - record.start_min) / 60.0
        for excavator, tph in record.plan.excavator_tph.items():
            totals[excavator] += tph * hours
    return totals


def site_rows(replay: LiveReplay, minute: float) -> dict[str, Any]:
    samples = replay.trace.samples
    sample = samples[min(len(samples) - 1, int(minute))]
    activities = [line.position(minute, replay.scenario.go_line).activity for line in replay.timelines.values()]
    ramps = [
        {"id": o.segment_id, "truck_id": o.truck_id, "direction": o.direction.value, "loaded": o.loaded}
        for o in replay.trace.occupancy
        if o.entered <= minute < o.left
    ]
    return {
        "dumps": [{"id": d, "queue": q} for d, q in sample.dump_queue.items()],
        "fuel_bay": {
            "queue": sample.fuel_queue,
            "fuelling": sum(1 for a in activities if a == Activity.FUELLING),
            "refuels": sum(1 for r in replay.trace.refuels if r.started <= minute),
        },
        "ramps": ramps,
        "trucks_by_activity": {a.value: activities.count(a) for a in Activity if a in activities},
    }


def live_state(replay: LiveReplay, minute: float) -> dict[str, Any]:
    plan_record = replay.plan_at(minute)
    planned_so_far = sum(_planned_tonnes(replay, minute).values())
    recent = [r for r in replay.decisions_until(minute) if r.decision.kind != DecisionKind.WAIT][-RECENT_DECISIONS:]
    return {
        "time_min": round(minute, 3),
        "shift_start_minute": replay.scenario.shift_start_minute,
        "shift_minutes": replay.result.shift_minutes,
        "policy": replay.result.config.policy.value,
        "synthetic": True,
        "trucks": truck_rows(replay, minute),
        "excavators": excavator_rows(replay, minute),
        **site_rows(replay, minute),
        "kpis": replay.kpis_at(minute).as_dict(),
        "plan": {
            "since_min": round(plan_record.start_min, 2),
            "trigger": plan_record.trigger,
            "total_tph": round(plan_record.plan.total_tph, 1),
            "planned_avg_tph": round(planned_so_far * 60.0 / max(minute, 1e-9), 1),
            "truck_bound": plan_record.plan.truck_bound(),
            "notes": list(plan_record.plan.notes),
        },
        "recent_decisions": [decision_summary(r) for r in reversed(recent)],
    }
