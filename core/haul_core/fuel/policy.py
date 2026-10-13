"""Fuel scheduling: when to insert a refuel trip at a truck's decision point.

``SHIFT_CHANGE`` is the common practice and the baseline: every truck below a threshold refuels at
the start of the shift, so the bay jams, and later only trucks at the floor refuel. ``SCHEDULED``
refuels at the floor regardless, and inside the refuel window only when the queue predicted from
trucks already at or heading to the bay is short, which spreads refuelling over the shift.
"""

from __future__ import annotations

import heapq
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from .. import messages

IDLE_LPH = 14.0
LOADED_LPH = 62.0
EMPTY_LPH = 36.0
LOADED_GRADE_FACTOR = 0.12
EMPTY_GRADE_FACTOR = 0.10


class FuelMode(StrEnum):
    SHIFT_CHANGE = "shift_change"
    SCHEDULED = "scheduled"


@dataclass(frozen=True)
class FuelPolicy:
    mode: FuelMode
    floor_pct: float = 15.0
    window_pct: float = 40.0
    max_bay_wait_min: float = 4.0
    shift_change_pct: float = 55.0


@dataclass(frozen=True)
class RefuelDecision:
    refuel: bool
    reason: str


def burn_litres(minutes: float, grade_pct: float, loaded: bool) -> float:
    base, factor = (LOADED_LPH, LOADED_GRADE_FACTOR) if loaded else (EMPTY_LPH, EMPTY_GRADE_FACTOR)
    return minutes / 60.0 * base * (1.0 + factor * max(0.0, grade_pct))


def idle_litres(minutes: float) -> float:
    return minutes / 60.0 * IDLE_LPH


def predict_bay_wait(
    arrival_min: float,
    busy_until: Sequence[float],
    queued_arrivals: Sequence[tuple[float, float]],
    nozzles: int,
) -> float:
    """Minutes a truck arriving at ``arrival_min`` would wait for a nozzle.

    ``busy_until`` holds the end times of trucks being served, ``queued_arrivals`` the arrival time and
    service minutes of trucks waiting at or heading to the bay. Service is first come, first served, so
    only trucks arriving before this one can delay it.
    """

    free = sorted(busy_until)[:nozzles]
    free += [0.0] * (nozzles - len(free))
    heapq.heapify(free)
    for arrives, service in sorted(queued_arrivals):
        if arrives > arrival_min:
            break
        start = max(arrives, heapq.heappop(free))
        heapq.heappush(free, start + service)
    return max(0.0, free[0] - arrival_min)


def decide_refuel(
    policy: FuelPolicy, fuel_pct: float, predicted_wait_min: float, at_shift_start: bool
) -> RefuelDecision:
    if fuel_pct <= policy.floor_pct:
        return RefuelDecision(True, messages.REFUEL_FLOOR.format(fuel=fuel_pct, floor=policy.floor_pct))
    if policy.mode == FuelMode.SHIFT_CHANGE:
        if at_shift_start and fuel_pct < policy.shift_change_pct:
            text = messages.REFUEL_SHIFT_CHANGE.format(fuel=fuel_pct, threshold=policy.shift_change_pct)
            return RefuelDecision(True, text)
        return RefuelDecision(False, "")
    if fuel_pct > policy.window_pct:
        return RefuelDecision(False, "")
    if predicted_wait_min <= policy.max_bay_wait_min:
        text = messages.REFUEL_WINDOW.format(fuel=fuel_pct, wait=predicted_wait_min, limit=policy.max_bay_wait_min)
        return RefuelDecision(True, text)
    return RefuelDecision(False, messages.REFUEL_DEFER.format(fuel=fuel_pct, wait=predicted_wait_min))
