"""Keep the upper-stage plan current: re-solve whenever equipment goes down or comes back."""

from __future__ import annotations

from ..payload.reconcile import PlanSegment
from ..plan.inputs import plan_input
from ..plan.lp import solve_plan
from ..plan.model import Plan
from .trace import PlanRecord
from .world import World

TRIGGER_SHIFT_START = "shift_start"
TRIGGER_EXCAVATOR_DOWN = "excavator_down"
TRIGGER_EXCAVATOR_UP = "excavator_up"
TRIGGER_TRUCK_DOWN = "truck_down"
TRIGGER_TRUCK_UP = "truck_up"


class Planner:
    def __init__(self, world: World) -> None:
        self.world = world
        self.plan: Plan = self._solve(with_marginal=True)
        self.epoch = 0.0
        for excavator in world.excavators.values():
            excavator.accrue(0.0, self.plan.rate(excavator.id))
        world.trace.plans.append(PlanRecord(0.0, TRIGGER_SHIFT_START, self.plan))

    def _solve(self, with_marginal: bool) -> Plan:
        world = self.world
        down = {e.id for e in world.excavators.values() if e.down}
        data = plan_input(world.scenario, world.network, world.trucks_up(), down)
        return solve_plan(data, with_marginal=with_marginal)

    def replan(self, trigger: str) -> None:
        world = self.world
        self.plan = self._solve(with_marginal=True)
        self.epoch = world.now
        for excavator in world.excavators.values():
            excavator.accrue(world.now, self.plan.rate(excavator.id))
        for destination in world.destinations.values():
            destination.delivered_since_epoch = {}
        world.trace.plans.append(PlanRecord(world.now, trigger, self.plan))

    def segments(self, until_min: float) -> list[PlanSegment]:
        records = self.world.trace.plans
        ends = [record.start_min for record in records[1:]] + [until_min]
        return [
            PlanSegment(record.start_min, end, dict(record.plan.excavator_tph))
            for record, end in zip(records, ends, strict=True)
        ]
