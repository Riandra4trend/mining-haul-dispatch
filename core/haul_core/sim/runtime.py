"""Mutable runtime state of the equipment during a simulated shift."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

import simpy

from ..dispatch.fixed import Loop
from ..dispatch.model import ExcavatorView
from ..plan.model import Plan
from ..scenario.model import DestinationSpec, ExcavatorSpec, FuelBaySpec


@dataclass(eq=False)
class TruckRuntime:
    id: str
    node: str
    fuel_l: float
    failures: list[tuple[float, float]]
    loaded: bool = False
    payload_t: float = 0.0
    loop: Loop | None = None
    down: bool = False
    load_done: simpy.Event | None = None
    redirect: simpy.Event | None = None
    load_started: float | None = None
    source_excavator: str | None = None
    open_leg: int | None = None
    activity: str = "waiting"


@dataclass(eq=False)
class ExcavatorRuntime:
    spec: ExcavatorSpec
    load_minutes: float
    down: bool = False
    queue: deque[TruckRuntime] = field(default_factory=deque)
    loading: TruckRuntime | None = None
    load_end: float = 0.0
    incoming: dict[str, float] = field(default_factory=dict)
    loaded_t: float = 0.0
    expected_t: float = 0.0
    accrued_at: float = 0.0
    planned_tph: float = 0.0
    wake: simpy.Event | None = None
    idle_since: float | None = None
    down_since: float | None = None
    idle_min: float = 0.0
    down_min: float = 0.0
    loads: int = 0

    @property
    def id(self) -> str:
        return self.spec.id

    def free_at(self, now: float) -> float:
        clock = self.load_end if self.loading is not None else now
        present = {truck.id for truck in self.queue}
        clock += self.load_minutes * len(self.queue)
        current = self.loading.id if self.loading is not None else None
        for eta in sorted(eta for truck, eta in self.incoming.items() if truck not in present and truck != current):
            clock = max(clock, eta) + self.load_minutes
        return clock

    def accrue(self, now: float, new_rate: float) -> None:
        self.expected_t += self.planned_tph * (now - self.accrued_at) / 60.0
        self.accrued_at = now
        self.planned_tph = new_rate

    def mean_payload(self, target_t: float) -> float:
        return self.loaded_t / self.loads if self.loads else target_t

    def view(self, now: float, plan: Plan, payload_t: float) -> ExcavatorView:
        expected = self.expected_t + self.planned_tph * (now - self.accrued_at) / 60.0
        return ExcavatorView(
            id=self.id,
            planned_tph=0.0 if self.down else plan.rate(self.id),
            expected_t=expected,
            committed_t=self.loaded_t + self.mean_payload(payload_t) * len(self.incoming),
            free_at_min=self.free_at(now),
            load_minutes=self.load_minutes,
            operational=not self.down,
        )


@dataclass(eq=False)
class DestinationRuntime:
    spec: DestinationSpec
    resource: simpy.Resource
    delivered_since_epoch: dict[str, float] = field(default_factory=dict)

    @property
    def id(self) -> str:
        return self.spec.id

    def credit(self, excavator_id: str, tonnes: float) -> None:
        self.delivered_since_epoch[excavator_id] = self.delivered_since_epoch.get(excavator_id, 0.0) + tonnes


@dataclass(eq=False)
class FuelBayRuntime:
    spec: FuelBaySpec
    resource: simpy.Resource
    busy_until: dict[str, float] = field(default_factory=dict)
    heading: dict[str, tuple[float, float]] = field(default_factory=dict)
    waiting: int = 0
