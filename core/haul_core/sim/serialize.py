"""JSON-ready views of plans and comparisons, shared by the command line and the API."""

from __future__ import annotations

from typing import Any

from ..plan.model import Plan
from .replications import Comparison, Interval

SYNTHETIC_NOTE = "Synthetic data: simulated shifts on a fictional pit, not measurements from a real site."


def interval_dict(interval: Interval) -> dict[str, float | int]:
    return {
        "mean": round(interval.mean, 3),
        "low": round(interval.low, 3),
        "high": round(interval.high, 3),
        "sd": round(interval.sd, 3),
        "n": interval.n,
    }


def comparison_dict(comparison: Comparison) -> dict[str, Any]:
    return {
        "synthetic": True,
        "note": SYNTHETIC_NOTE,
        "replications": comparison.replications,
        "shift_hours": comparison.shift_hours,
        "trucks": comparison.trucks,
        "seed": comparison.seed,
        "baseline": comparison.baseline.value,
        "elapsed_s": comparison.elapsed_s,
        "runs": {
            policy.value: [{kpi.value: round(value, 4) for kpi, value in run.items()} for run in runs]
            for policy, runs in comparison.runs.items()
        },
        "policies": [
            {"policy": s.policy.value, "kpis": {kpi.value: interval_dict(i) for kpi, i in s.kpis.items()}}
            for s in comparison.summaries
        ],
        "differences": [
            {
                "policy": d.policy.value,
                "baseline": d.baseline.value,
                "kpi": d.kpi.value,
                "interval": interval_dict(d.interval),
                "conclusive": d.conclusive,
            }
            for d in comparison.differences
        ],
    }


def plan_dict(plan: Plan) -> dict[str, Any]:
    return {
        "total_tph": round(plan.total_tph, 1),
        "trucks_available": plan.trucks_available,
        "trucks_effective": round(plan.trucks_effective, 2),
        "trucks_required": round(plan.trucks_required, 2),
        "truck_bound": plan.truck_bound(),
        "marginal_truck_tph": None if plan.marginal_truck_tph is None else round(plan.marginal_truck_tph, 1),
        "routes": [
            {
                "excavator_id": r.excavator_id,
                "destination_id": r.destination_id,
                "tph": round(r.tph, 1),
                "trucks": round(r.trucks, 2),
                "cycle_minutes": round(r.cycle_minutes, 2),
            }
            for r in plan.routes
        ],
        "empty_routes": [
            {
                "destination_id": e.destination_id,
                "excavator_id": e.excavator_id,
                "tph": round(e.tph, 1),
                "trucks": round(e.trucks, 2),
            }
            for e in plan.empty_routes
        ],
        "excavator_tph": {k: round(v, 1) for k, v in plan.excavator_tph.items()},
        "destination_tph": {k: round(v, 1) for k, v in plan.destination_tph.items()},
        "binding": [{"kind": b.kind.value, "subject": b.subject, "limit": round(b.limit, 1)} for b in plan.binding],
        "blend": None
        if plan.blend is None
        else {
            "destination_id": plan.blend.destination_id,
            "tph": round(plan.blend.tph, 1),
            "cv_kcal_kg": plan.blend.cv_kcal_kg,
            "ash_pct": plan.blend.ash_pct,
            "within_band": plan.blend.within_band,
        },
        "shortfalls": {k: round(v, 1) for k, v in plan.shortfalls.items()},
        "notes": list(plan.notes),
    }
