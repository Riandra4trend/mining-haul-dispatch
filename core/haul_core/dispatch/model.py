"""Lower-stage dispatch: what a decision sees and what it records."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum


class DecisionKind(StrEnum):
    ASSIGN = "assign"
    ROUTE = "route"
    REFUEL = "refuel"
    WAIT = "wait"


class DecisionMethod(StrEnum):
    GREEDY = "greedy"
    HUNGARIAN = "hungarian"
    FIXED = "fixed"
    PLAN_SHARE = "plan_share"
    FUEL_POLICY = "fuel_policy"


@dataclass(frozen=True)
class ExcavatorView:
    """An excavator as the dispatcher sees it at one moment.

    ``expected_t`` is the tonnage the plans in force so far asked of this face, accrued across plan
    changes. ``committed_t`` counts tonnes already loaded plus the face's mean payload for every truck
    sent there and not yet loaded, so a burst of decisions cannot all chase the same gap.
    ``free_at_min`` is when the excavator would finish the trucks already committed to it.
    """

    id: str
    planned_tph: float
    expected_t: float
    committed_t: float
    free_at_min: float
    load_minutes: float
    operational: bool = True


@dataclass(frozen=True)
class DispatchContext:
    """How the minutes a truck needs to start loading are priced against minutes behind plan.

    Travel is charged in full. A predicted queue is charged at half weight: the prediction assumes
    every committed truck arrives on time, and a truck waiting at a face still guarantees that the
    excavator will not stand idle. The weights were chosen by comparing simulated shifts (see
    docs/architecture.md), not by tuning to one seed.
    """

    now_min: float
    payload_t: float
    excavators: tuple[ExcavatorView, ...]
    travel_weight: float = 1.0
    queue_weight: float = 0.5


@dataclass(frozen=True)
class TruckRequest:
    truck_id: str
    node: str
    travel_minutes: Mapping[str, float]


@dataclass(frozen=True)
class Candidate:
    target: str
    behind_min: float
    travel_min: float
    queue_min: float
    score: float
    rate_tph: float = 0.0


@dataclass(frozen=True)
class Decision:
    truck_id: str
    kind: DecisionKind
    target: str | None
    method: DecisionMethod
    reason: str
    candidates: tuple[Candidate, ...] = ()
    runner_up: str | None = None
    batch_size: int = 1


@dataclass(frozen=True)
class RouteView:
    destination_id: str
    planned_tph: float
    delivered_t: float
    travel_min: float
