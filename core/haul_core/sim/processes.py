"""The SimPy processes: one per excavator, one per truck, and a once-a-minute sampler."""

from __future__ import annotations

import math
from collections.abc import Generator
from typing import Any

import simpy

from ..dispatch.model import Decision, DecisionKind, DecisionMethod
from .dispatcher import SimDispatcher
from .planner import TRIGGER_EXCAVATOR_DOWN, TRIGGER_EXCAVATOR_UP, Planner
from .rng import Source, mean_one_lognormal
from .runtime import ExcavatorRuntime, TruckRuntime
from .steps import break_down_if_due, dump_at, load_at, refuel_trip, wait_here
from .trace import Activity, EquipmentEvent, MinuteSample
from .travel import travel
from .world import World

WAIT_RETRY_MIN = 3.0
MIN_PAYLOAD_FACTOR = 0.6

Process = Generator[simpy.Event, Any, Any]


def excavator_process(world: World, planner: Planner, excavator: ExcavatorRuntime) -> Process:
    failures = world.excavator_failures(excavator.id)
    load_rng = world.streams.get(Source.LOAD_TIME, excavator.id)
    payload_rng = world.streams.get(Source.PAYLOAD, excavator.id)
    spec, target = excavator.spec, world.scenario.fleet.payload_t
    while True:
        next_failure = failures[0][0] if failures else math.inf
        if world.now >= next_failure:
            _, repair = failures.pop(0)
            yield from _excavator_down(world, planner, excavator, repair)
            continue
        if not excavator.queue:
            excavator.idle_since, excavator.wake = world.now, world.env.event()
            waits: list[simpy.Event] = [excavator.wake]
            if next_failure < math.inf:
                waits.append(world.env.timeout(next_failure - world.now))
            yield world.env.any_of(waits)
            excavator.idle_min += world.now - excavator.idle_since
            excavator.idle_since, excavator.wake = None, None
            continue
        truck = excavator.queue.popleft()
        truck.load_started = world.now
        if truck.open_leg is not None:
            world.leave(truck, truck.open_leg)
        world.stay(truck, Activity.LOADING)
        minutes = excavator.load_minutes * mean_one_lognormal(load_rng, spec.load_cv)
        excavator.loading, excavator.load_end = truck, world.now + minutes
        yield world.env.timeout(minutes)
        payload = target * max(MIN_PAYLOAD_FACTOR, float(payload_rng.normal(spec.payload_mean, spec.payload_sd)))
        excavator.loading = None
        excavator.loads += 1
        excavator.loaded_t += payload
        excavator.incoming.pop(truck.id, None)
        if truck.load_done is not None:
            truck.load_done.succeed(payload)


def _excavator_down(world: World, planner: Planner, excavator: ExcavatorRuntime, repair: float) -> Process:
    excavator.down, excavator.down_since = True, world.now
    world.trace.equipment.append(EquipmentEvent(world.now, excavator.id, is_truck=False, up=False))
    for truck in list(excavator.queue):
        if truck.redirect is not None and not truck.redirect.triggered:
            truck.redirect.succeed()
    excavator.queue.clear()
    planner.replan(TRIGGER_EXCAVATOR_DOWN)
    yield world.env.timeout(repair)
    excavator.down_min += world.now - excavator.down_since
    excavator.down, excavator.down_since = False, None
    world.trace.equipment.append(EquipmentEvent(world.now, excavator.id, is_truck=False, up=True))
    planner.replan(TRIGGER_EXCAVATOR_UP)


def truck_process(
    world: World, dispatcher: SimDispatcher, planner: Planner, truck: TruckRuntime, release: float
) -> Process:
    if release > 0:
        yield from wait_here(world, truck, release)
    first = True
    while True:
        yield from break_down_if_due(world, planner, truck)
        refuel = dispatcher.refuel_check(truck, at_shift_start=first)
        first = False
        if refuel.refuel:
            fuel_node = world.fuel_bay.spec.node
            dispatcher.record(
                truck, Decision(truck.id, DecisionKind.REFUEL, fuel_node, DecisionMethod.FUEL_POLICY, refuel.reason)
            )
            yield from refuel_trip(world, truck)
            continue
        decision = yield dispatcher.request_assignment(truck)
        if decision.kind != DecisionKind.ASSIGN or decision.target is None:
            yield from wait_here(world, truck, WAIT_RETRY_MIN)
            continue
        excavator = world.excavators[decision.target]
        yield from travel(world, truck, world.network.route(truck.node, excavator.spec.node, loaded=False))
        loaded = yield from load_at(world, truck, excavator)
        if not loaded:
            continue
        loaded_at = world.now
        route = dispatcher.route(truck, excavator)
        dispatcher.record(truck, route)
        destination = world.destinations[route.target or ""]
        destination.credit(excavator.id, truck.payload_t)
        yield from travel(world, truck, world.network.route(excavator.spec.node, destination.spec.node, loaded=True))
        yield from dump_at(world, truck, destination, loaded_at)


def sampler(world: World) -> Process:
    minute = 0
    while True:
        excavators = world.excavators.values()
        activities: dict[str, int] = {}
        for truck in world.trucks.values():
            activities[truck.activity] = activities.get(truck.activity, 0) + 1
        world.trace.samples.append(
            MinuteSample(
                minute=minute,
                excavator_queue={e.id: len(e.queue) for e in excavators},
                excavator_state={e.id: _state(e) for e in excavators},
                dump_queue={d.id: len(d.resource.queue) for d in world.destinations.values()},
                fuel_queue=world.fuel_bay.waiting,
                tonnes=round(world.tonnes, 1),
                activities=activities,
            )
        )
        minute += 1
        yield world.env.timeout(1.0)


def _state(excavator: ExcavatorRuntime) -> str:
    if excavator.down:
        return "down"
    return "loading" if excavator.loading is not None else "idle"
