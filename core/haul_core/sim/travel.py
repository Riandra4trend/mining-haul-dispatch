"""Drive a truck along a route arc by arc, booking and gating every single-lane segment it uses."""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

import simpy

from ..fuel.policy import burn_litres
from ..network.graph import Arc, Route
from ..network.model import Direction
from .rng import Source, mean_one_lognormal
from .runtime import TruckRuntime
from .trace import Activity, Leg, RampStop
from .world import World

BOOKING_MARGIN = 1.1
RAMP_STOP_MIN = 0.05
STALE_BOOKING_MIN = 5.0
TRAVEL_SIGMA = 0.06
RESTART_PENALTY_MIN = 0.4
EPSILON = 1e-9

Process = Generator[simpy.Event, Any, Any]


def book_climbs_ahead(world: World, truck: TruckRuntime, route: Route) -> None:
    """Under ramp control a loaded truck books every single-lane climb on its route as it sets off.

    Each climb is booked from the moment the truck can start it, chained from the climb before, so a
    hold at the face moves the later windows with it. Priority lets these bookings displace empty
    trucks that have not entered yet; they wait at the crest or at a passing bay instead of making the
    loaded truck stop part way up the grade.
    """

    if not (world.traits.ramp_control and route.loaded):
        return
    clock = world.now
    for arc in route.arcs:
        expected = arc.minutes(True)
        if arc.single_lane and arc.direction == Direction.UP:
            book = world.ramps[arc.road_id]
            result = book.book(truck.id, arc.direction, clock, expected * BOOKING_MARGIN, True, priority_rule=True)
            clock = result.booking.start
        clock += expected


def travel(world: World, truck: TruckRuntime, route: Route) -> Process:
    book_climbs_ahead(world, truck, route)
    rng = world.streams.get(Source.TRAVEL, truck.id)
    activity = Activity.TRAVEL_LOADED if route.loaded else Activity.TRAVEL_EMPTY
    for index, arc in enumerate(route.arcs):
        minutes = arc.minutes(route.loaded) * mean_one_lognormal(rng, TRAVEL_SIGMA)
        if arc.single_lane:
            on_grade = route.loaded and arc.direction == Direction.UP and index > 0
            stopped = yield from enter_single_lane(world, truck, arc, route.loaded, on_grade)
            if stopped and on_grade:
                minutes += RESTART_PENALTY_MIN
        start_fuel = truck.fuel_l
        truck.fuel_l = max(0.0, truck.fuel_l - burn_litres(minutes, arc.grade_pct, route.loaded))
        truck.activity = activity.value
        leg = Leg(
            truck.id, world.now, world.now + minutes, activity, arc.src, arc.dst, arc.road_id, route.loaded, start_fuel
        )
        leg.fuel_end_l = truck.fuel_l
        world.trace.legs.append(leg)
        yield world.env.timeout(minutes)
        truck.node = arc.dst
        if arc.single_lane:
            world.ramps[arc.road_id].leave(truck.id, world.now)
            world.open_gate(arc.road_id)


def enter_single_lane(world: World, truck: TruckRuntime, arc: Arc, loaded: bool, on_grade: bool) -> Process:
    """Wait for a booked window and a clear segment, then enter. Returns whether the truck had to stop.

    A loaded truck that stops part way up a climb (``on_grade``, at a passing bay) restarts on the
    grade, which costs ``RESTART_PENALTY_MIN``. A truck held at its loading face before the first climb
    was standing still anyway, so that hold costs only the wait.
    """

    book = world.ramps[arc.road_id]
    book.purge(world.now, STALE_BOOKING_MIN)
    duration = arc.minutes(loaded) * BOOKING_MARGIN
    priority_rule = world.traits.ramp_control
    book.book(truck.id, arc.direction, world.now, duration, loaded, priority_rule)
    arrived = world.now
    waiting: int | None = None
    while True:
        booking = book.booking_of(truck.id)
        if booking is None:
            book.book(truck.id, arc.direction, world.now, duration, loaded, priority_rule)
            continue
        ready = booking.start <= world.now + EPSILON and book.is_clear(arc.direction)
        if ready:
            break
        if waiting is None:
            waiting = world.stay(truck, Activity.RAMP_WAIT)
        if booking.start > world.now + EPSILON:
            yield world.env.timeout(booking.start - world.now)
        else:
            yield world.gates[arc.road_id]
    if waiting is not None:
        world.leave(truck, waiting)
    waited = world.now - arrived
    stopped = waited > RAMP_STOP_MIN
    if stopped:
        stop = RampStop(truck.id, arc.road_id, arrived, waited, loaded, arc.direction, on_grade)
        world.trace.ramp_stops.append(stop)
    book.enter(truck.id, arc.direction, world.now, loaded)
    return stopped
