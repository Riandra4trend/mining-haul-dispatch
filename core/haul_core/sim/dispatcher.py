"""The dispatcher inside the simulation: batches decisions, applies the policy, records every reason."""

from __future__ import annotations

from itertools import count

import simpy

from .. import messages
from ..dispatch.fixed import allocate_loops, fixed_assignment
from ..dispatch.lower import assign_jointly
from ..dispatch.model import Decision, DecisionKind, DecisionMethod, DispatchContext, RouteView, TruckRequest
from ..dispatch.route import choose_destination
from ..fuel.policy import RefuelDecision, decide_refuel, predict_bay_wait
from .planner import Planner
from .runtime import ExcavatorRuntime, TruckRuntime
from .trace import DecisionRecord
from .world import World

TRAVEL_WEIGHT = 1.0
QUEUE_WEIGHT = 0.5


class SimDispatcher:
    def __init__(self, world: World, planner: Planner) -> None:
        self.world = world
        self.planner = planner
        self._pending: list[tuple[TruckRuntime, simpy.Event]] = []
        self._flush_scheduled = False
        self._ids = count(1)
        self.travel_weight = TRAVEL_WEIGHT
        self.queue_weight = QUEUE_WEIGHT
        if not world.traits.dynamic:
            ids = list(world.trucks)
            loops = allocate_loops(planner.plan, ids, self._return_minutes)
            for truck_id, loop in loops.items():
                world.trucks[truck_id].loop = loop

    def _return_minutes(self, destination_id: str, excavator_id: str) -> float:
        world = self.world
        dest, exc = world.destinations[destination_id].spec.node, world.excavators[excavator_id].spec.node
        return world.network.minutes(dest, exc, loaded=False)

    def record(self, truck: TruckRuntime, decision: Decision) -> None:
        world = self.world
        record = DecisionRecord(next(self._ids), world.now, truck.node, world.fuel_pct(truck), decision)
        world.trace.decisions.append(record)

    def request_assignment(self, truck: TruckRuntime) -> simpy.Event:
        event = self.world.env.event()
        self._pending.append((truck, event))
        if not self._flush_scheduled:
            self._flush_scheduled = True
            timer = self.world.env.timeout(0)
            timer.callbacks.append(self._flush)
        return event

    def _flush(self, _: simpy.Event) -> None:
        pending, self._pending, self._flush_scheduled = self._pending, [], False
        trucks = [truck for truck, _ in pending]
        decisions = self._dynamic(trucks) if self.world.traits.dynamic else [self._fixed(t) for t in trucks]
        by_truck = {decision.truck_id: decision for decision in decisions}
        for truck, event in pending:
            decision = by_truck[truck.id]
            self.record(truck, decision)
            if decision.kind == DecisionKind.ASSIGN and decision.target is not None:
                self._commit(truck, self.world.excavators[decision.target])
            event.succeed(decision)

    def _commit(self, truck: TruckRuntime, excavator: ExcavatorRuntime) -> None:
        world = self.world
        eta = world.now + world.network.minutes(truck.node, excavator.spec.node, loaded=False)
        excavator.incoming[truck.id] = eta

    def context(self) -> DispatchContext:
        world = self.world
        payload = world.scenario.fleet.payload_t
        views = tuple(e.view(world.now, self.planner.plan, payload) for e in world.excavators.values())
        return DispatchContext(world.now, payload, views, self.travel_weight, self.queue_weight)

    def _dynamic(self, trucks: list[TruckRuntime]) -> list[Decision]:
        world = self.world
        requests = [
            TruckRequest(
                truck.id,
                truck.node,
                {e.id: world.network.minutes(truck.node, e.spec.node, loaded=False) for e in world.excavators.values()},
            )
            for truck in trucks
        ]
        return assign_jointly(requests, self.context())

    def _fixed(self, truck: TruckRuntime) -> Decision:
        world = self.world
        if truck.loop is None:
            return Decision(truck.id, DecisionKind.WAIT, None, DecisionMethod.FIXED, "")
        home = world.excavators[truck.loop.excavator_id]
        material = home.spec.material
        operational = {e.id: not e.down for e in world.excavators.values()}
        nearest = world.materials_by_distance(truck.node, material)
        return fixed_assignment(truck.id, truck.loop, operational, nearest, material.value)

    def route(self, truck: TruckRuntime, excavator: ExcavatorRuntime) -> Decision:
        world = self.world
        node = excavator.spec.node
        options = [
            RouteView(
                d.id,
                self.planner.plan.route_rate(excavator.id, d.id),
                d.delivered_since_epoch.get(excavator.id, 0.0),
                world.network.minutes(node, d.spec.node, loaded=True),
            )
            for d in world.destinations.values()
            if d.spec.accepts == excavator.spec.material
        ]
        nearest = min(options, key=lambda option: option.travel_min)
        loop = truck.loop
        if loop is not None and not world.traits.dynamic:
            target = loop.destination_id if loop.excavator_id == excavator.id else nearest.destination_id
            reason = messages.ROUTE_FIXED.format(target=target)
            return Decision(truck.id, DecisionKind.ROUTE, target, DecisionMethod.FIXED, reason)
        elapsed = world.now - self.planner.epoch
        return choose_destination(truck.id, excavator.id, elapsed, options, nearest, excavator.spec.material.value)

    def refuel_check(self, truck: TruckRuntime, at_shift_start: bool) -> RefuelDecision:
        world = self.world
        bay = world.fuel_bay
        travel = world.network.minutes(truck.node, bay.spec.node, loaded=False)
        wait = predict_bay_wait(
            world.now + travel, list(bay.busy_until.values()), list(bay.heading.values()), bay.spec.nozzles
        )
        return decide_refuel(world.fuel_policy, world.fuel_pct(truck), wait, at_shift_start)
