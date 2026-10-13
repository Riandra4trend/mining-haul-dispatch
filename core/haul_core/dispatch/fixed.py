"""The baseline: each truck keeps one excavator-to-dump loop for the whole shift.

Loops are allocated once at shift start, in proportion to the trucks each planned route needs when
every truck returns to its own excavator, rounded by largest remainder. When the home excavator is
down, the truck goes to the nearest working face of the same material, as a supervisor would radio.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from .. import messages
from ..plan.model import Plan
from .model import Decision, DecisionKind, DecisionMethod


@dataclass(frozen=True)
class Loop:
    excavator_id: str
    destination_id: str


def allocate_loops(
    plan: Plan,
    truck_ids: Sequence[str],
    return_minutes: Callable[[str, str], float],
) -> dict[str, Loop]:
    weights = [
        (
            Loop(r.excavator_id, r.destination_id),
            r.tph * (r.cycle_minutes + return_minutes(r.destination_id, r.excavator_id)),
        )
        for r in plan.routes
    ]
    total = sum(weight for _, weight in weights)
    if total <= 0 or not truck_ids:
        return {}
    exact = [(loop, weight * len(truck_ids) / total) for loop, weight in weights]
    counts = {loop: math.floor(share) for loop, share in exact}
    left = len(truck_ids) - sum(counts.values())
    for loop, _ in sorted(exact, key=lambda item: item[1] - math.floor(item[1]), reverse=True)[:left]:
        counts[loop] += 1
    ordered = [loop for loop, _ in exact for _ in range(counts[loop])]
    return dict(zip(truck_ids, ordered, strict=True))


def fixed_assignment(
    truck_id: str,
    loop: Loop,
    operational: Mapping[str, bool],
    same_material_by_distance: Sequence[str],
    material: str,
) -> Decision:
    if operational.get(loop.excavator_id, False):
        reason = messages.FIXED_HOME.format(target=loop.excavator_id)
        return Decision(truck_id, DecisionKind.ASSIGN, loop.excavator_id, DecisionMethod.FIXED, reason)
    fallback = next(
        (e for e in same_material_by_distance if e != loop.excavator_id and operational.get(e, False)), None
    )
    if fallback is None:
        reason = messages.FIXED_NONE.format(home=loop.excavator_id, material=material)
        return Decision(truck_id, DecisionKind.WAIT, None, DecisionMethod.FIXED, reason)
    reason = messages.FIXED_FALLBACK.format(home=loop.excavator_id, target=fallback, material=material)
    return Decision(truck_id, DecisionKind.ASSIGN, fallback, DecisionMethod.FIXED, reason)
