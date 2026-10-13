"""Truck steps that happen at one place: loading, dumping, refuelling, breakdowns and waiting."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

import simpy

from .planner import TRIGGER_TRUCK_DOWN, TRIGGER_TRUCK_UP, Planner
from .rng import Source, mean_one_lognormal
from .runtime import DestinationRuntime, ExcavatorRuntime, TruckRuntime
from .trace import Activity, EquipmentEvent, LoadRecord, RefuelRecord
from .travel import travel
from .world import World

DUMP_SIGMA = 0.15

Process = Generator[simpy.Event, Any, Any]


def load_at(world: World, truck: TruckRuntime, excavator: ExcavatorRuntime) -> Process:
    if excavator.down:
        excavator.incoming.pop(truck.id, None)
        return False
    env = world.env
    truck.load_done, truck.redirect, truck.load_started = env.event(), env.event(), None
    arrived = world.now
    world.stay(truck, Activity.QUEUE_LOAD)
    excavator.queue.append(truck)
    if excavator.wake is not None and not excavator.wake.triggered:
        excavator.wake.succeed()
    result = yield truck.load_done | truck.redirect
    started = truck.load_started if truck.load_started is not None else world.now
    world.trace.add_queue(truck.id, started - arrived)
    if truck.open_leg is not None:
        world.leave(truck, truck.open_leg)
    if truck.load_done not in result:
        excavator.incoming.pop(truck.id, None)
        return False
    truck.loaded = True
    truck.payload_t = float(result[truck.load_done])
    truck.source_excavator = excavator.id
    return True


def dump_at(world: World, truck: TruckRuntime, destination: DestinationRuntime, loaded_at: float) -> Process:
    arrived = world.now
    queue_leg = world.stay(truck, Activity.QUEUE_DUMP)
    with destination.resource.request() as request:
        yield request
        world.trace.add_queue(truck.id, world.now - arrived)
        world.leave(truck, queue_leg)
        dumping = world.stay(truck, Activity.DUMPING)
        rng = world.streams.get(Source.DUMP_TIME, destination.id)
        yield world.env.timeout(destination.spec.dump_minutes * mean_one_lognormal(rng, DUMP_SIGMA))
        world.leave(truck, dumping)
    record = LoadRecord(
        ticket_id=world.next_ticket(),
        truck_id=truck.id,
        excavator_id=truck.source_excavator or "",
        destination_id=destination.id,
        loaded_at=loaded_at,
        dumped_at=world.now,
        net_t=round(truck.payload_t, 2),
        source=destination.spec.payload_source,
    )
    world.trace.loads.append(record)
    world.tonnes += truck.payload_t
    truck.loaded, truck.payload_t = False, 0.0


def refuel_trip(world: World, truck: TruckRuntime) -> Process:
    bay = world.fuel_bay
    tank = world.scenario.fleet.tank_l
    route = world.network.route(truck.node, bay.spec.node, loaded=False)
    bay.heading[truck.id] = (world.now + route.minutes, bay.spec.service_minutes(tank - truck.fuel_l))
    yield from travel(world, truck, route)
    arrived = world.now
    queue_leg = world.stay(truck, Activity.QUEUE_FUEL)
    bay.waiting += 1
    with bay.resource.request() as request:
        yield request
        bay.waiting -= 1
        bay.heading.pop(truck.id, None)
        world.leave(truck, queue_leg)
        started = world.now
        litres = tank - truck.fuel_l
        minutes = bay.spec.service_minutes(litres)
        bay.busy_until[truck.id] = world.now + minutes
        fuelling = world.stay(truck, Activity.FUELLING)
        yield world.env.timeout(minutes)
        bay.busy_until.pop(truck.id, None)
        truck.fuel_l = tank
        world.leave(truck, fuelling, idle=False)
    world.trace.refuels.append(RefuelRecord(truck.id, arrived, started, world.now, round(litres, 1)))


def break_down_if_due(world: World, planner: Planner, truck: TruckRuntime) -> Process:
    if not truck.failures or truck.failures[0][0] > world.now:
        return
    _, repair = truck.failures.pop(0)
    truck.down = True
    world.trace.equipment.append(EquipmentEvent(world.now, truck.id, is_truck=True, up=False))
    planner.replan(TRIGGER_TRUCK_DOWN)
    down = world.stay(truck, Activity.DOWN)
    yield world.env.timeout(repair)
    world.leave(truck, down, idle=False)
    truck.down = False
    world.trace.equipment.append(EquipmentEvent(world.now, truck.id, is_truck=True, up=True))
    planner.replan(TRIGGER_TRUCK_UP)


def wait_here(world: World, truck: TruckRuntime, minutes: float) -> Process:
    leg = world.stay(truck, Activity.WAITING)
    yield world.env.timeout(minutes)
    world.leave(truck, leg)
