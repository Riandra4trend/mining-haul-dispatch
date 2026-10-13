"""Choose where a loaded truck dumps: the planned route from its excavator furthest behind plan."""

from __future__ import annotations

from collections.abc import Sequence

from .. import messages
from .model import Candidate, Decision, DecisionKind, DecisionMethod, RouteView

MIN_PLANNED_TPH = 1e-6


def choose_destination(
    truck_id: str,
    excavator_id: str,
    elapsed_min: float,
    routes: Sequence[RouteView],
    fallback: RouteView,
    material: str,
) -> Decision:
    planned = [r for r in routes if r.planned_tph > MIN_PLANNED_TPH]
    if not planned:
        reason = messages.ROUTE_FALLBACK.format(
            excavator=excavator_id, target=fallback.destination_id, material=material
        )
        return Decision(truck_id, DecisionKind.ROUTE, fallback.destination_id, DecisionMethod.PLAN_SHARE, reason)
    candidates = sorted(
        (
            Candidate(
                target=r.destination_id,
                behind_min=elapsed_min - 60.0 * r.delivered_t / r.planned_tph,
                travel_min=r.travel_min,
                queue_min=0.0,
                score=elapsed_min - 60.0 * r.delivered_t / r.planned_tph,
                rate_tph=r.planned_tph,
            )
            for r in planned
        ),
        key=lambda c: (-c.score, c.travel_min),
    )
    chosen = candidates[0]
    if len(candidates) == 1:
        reason = messages.ROUTE_ONLY.format(excavator=excavator_id, target=chosen.target, travel=chosen.travel_min)
    else:
        template = messages.ROUTE_REASON if chosen.behind_min > 0 else messages.ROUTE_REASON_AHEAD
        reason = template.format(
            excavator=excavator_id,
            target=chosen.target,
            behind=chosen.behind_min,
            ahead=-chosen.behind_min,
            rate=chosen.rate_tph,
            travel=chosen.travel_min,
        )
    runner_up = candidates[1].target if len(candidates) > 1 else None
    return Decision(
        truck_id, DecisionKind.ROUTE, chosen.target, DecisionMethod.PLAN_SHARE, reason, tuple(candidates), runner_up
    )
