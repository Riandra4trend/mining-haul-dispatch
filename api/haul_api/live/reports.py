"""Payload compliance, reconciliation and KPI time series up to a minute of the replayed shift."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from haul_core.payload.policy import ComplianceReport, evaluate, histogram
from haul_core.payload.reconcile import PlanSegment, WeighedLoad, reconcile

from .replay import LiveReplay

SERIES_BIN_MIN = 15


def _compliance(report: ComplianceReport) -> dict[str, Any]:
    return {
        "loads": report.loads,
        "mean_pct": report.mean_pct,
        "share_over_110_pct": report.share_over_110_pct,
        "count_over_120": report.count_over_120,
        "mean_ok": report.mean_ok,
        "over_110_ok": report.over_110_ok,
        "over_120_ok": report.over_120_ok,
        "compliant": report.compliant,
        "bands": {band.value: count for band, count in report.bands.items()},
        "findings": list(report.findings),
    }


def _segments(replay: LiveReplay) -> list[PlanSegment]:
    plans = replay.trace.plans
    ends = [record.start_min for record in plans[1:]] + [replay.result.shift_minutes]
    return [PlanSegment(r.start_min, end, dict(r.plan.excavator_tph)) for r, end in zip(plans, ends, strict=True)]


def payload_report(replay: LiveReplay, minute: float) -> dict[str, Any]:
    target = replay.scenario.fleet.payload_t
    loads = [load for load in replay.trace.loads if load.dumped_at <= minute]
    by_excavator: dict[str, list[float]] = defaultdict(list)
    for load in loads:
        by_excavator[load.excavator_id].append(load.net_t)
    weighed = [WeighedLoad(load.excavator_id, load.destination_id, load.net_t, load.loaded_at) for load in loads]
    rows = reconcile(_segments(replay), weighed, target, minute, [e.id for e in replay.scenario.excavators])
    recent = sorted(loads, key=lambda load: load.dumped_at, reverse=True)[:12]
    return {
        "time_min": round(minute, 3),
        "target_t": target,
        "synthetic": True,
        "overall": _compliance(evaluate([load.net_t for load in loads], target)),
        "by_excavator": [
            {"excavator_id": spec.id, **_compliance(evaluate(by_excavator.get(spec.id, []), target))}
            for spec in replay.scenario.excavators
        ],
        "histogram": [
            {"low_pct": b.low_pct, "high_pct": b.high_pct, "count": b.count, "band": b.band.value}
            for b in histogram([load.net_t for load in loads], target)
        ],
        "reconciliation": [row.__dict__ for row in rows],
        "recent_tickets": [
            {
                "ticket_id": load.ticket_id,
                "truck_id": load.truck_id,
                "excavator_id": load.excavator_id,
                "destination_id": load.destination_id,
                "time_min": round(load.dumped_at, 2),
                "net_t": load.net_t,
                "source": load.source.value,
            }
            for load in recent
        ],
    }


def kpi_series(replay: LiveReplay, minute: float) -> list[dict[str, Any]]:
    bins: list[dict[str, Any]] = []
    loads = replay.trace.loads
    samples = replay.trace.samples
    for start in range(0, int(minute), SERIES_BIN_MIN):
        end = min(start + SERIES_BIN_MIN, int(minute))
        tonnes = sum(load.net_t for load in loads if start <= load.dumped_at < end)
        window = samples[start:end]
        states = [state for s in window for state in s.excavator_state.values()]
        working = sum(1 for state in states if state != "down")
        bins.append(
            {
                "start_min": start,
                "tph": round(tonnes * 60.0 / max(end - start, 1), 1),
                "idle_pct": round(100.0 * states.count("idle") / working, 1) if working else 0.0,
                "fuel_queue_max": max((s.fuel_queue for s in window), default=0),
                "excavator_queue": round(sum(sum(s.excavator_queue.values()) for s in window) / max(len(window), 1), 2),
            }
        )
    return bins
