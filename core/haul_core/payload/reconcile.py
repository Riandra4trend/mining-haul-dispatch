"""Reconcile weighed tonnes against the plan and against truck-count factor tonnes."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class PlanSegment:
    """One plan in force from ``start_min`` to ``end_min``, as planned tonnes per hour by excavator."""

    start_min: float
    end_min: float
    excavator_tph: Mapping[str, float]


@dataclass(frozen=True)
class WeighedLoad:
    excavator_id: str
    destination_id: str
    net_t: float
    time_min: float


@dataclass(frozen=True)
class ReconciliationRow:
    excavator_id: str
    planned_t: float
    loads: int
    factor_t: float
    weighed_t: float
    variance_vs_plan_pct: float | None
    factor_vs_weighed_pct: float | None


def planned_tonnes(segments: Sequence[PlanSegment], until_min: float) -> dict[str, float]:
    totals: dict[str, float] = {}
    for segment in segments:
        hours = max(0.0, min(segment.end_min, until_min) - segment.start_min) / 60.0
        for excavator, tph in segment.excavator_tph.items():
            totals[excavator] = totals.get(excavator, 0.0) + tph * hours
    return totals


def _pct(actual: float, reference: float) -> float | None:
    return None if reference <= 0 else round(100.0 * (actual - reference) / reference, 2)


def reconcile(
    segments: Sequence[PlanSegment],
    loads: Sequence[WeighedLoad],
    nominal_payload_t: float,
    until_min: float,
    excavator_ids: Sequence[str],
) -> tuple[ReconciliationRow, ...]:
    planned = planned_tonnes(segments, until_min)
    rows: list[ReconciliationRow] = []
    for excavator in excavator_ids:
        mine = [load for load in loads if load.excavator_id == excavator and load.time_min <= until_min]
        weighed = sum(load.net_t for load in mine)
        factor = len(mine) * nominal_payload_t
        plan_t = planned.get(excavator, 0.0)
        rows.append(
            ReconciliationRow(
                excavator_id=excavator,
                planned_t=round(plan_t, 1),
                loads=len(mine),
                factor_t=round(factor, 1),
                weighed_t=round(weighed, 1),
                variance_vs_plan_pct=_pct(weighed, plan_t),
                factor_vs_weighed_pct=_pct(factor, weighed),
            )
        )
    return tuple(rows)
