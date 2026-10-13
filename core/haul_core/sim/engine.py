"""Run one simulated shift and return its trace and KPIs."""

from __future__ import annotations

import math
from dataclasses import dataclass

import simpy

from ..network.graph import RoadNetwork
from ..payload.reconcile import PlanSegment
from ..scenario.model import Scenario
from .config import SimConfig
from .dispatcher import SimDispatcher
from .kpis import ShiftKpis, compute_kpis
from .planner import Planner
from .processes import excavator_process, sampler, truck_process
from .trace import Trace
from .world import World


@dataclass
class SimResult:
    config: SimConfig
    scenario: Scenario
    network: RoadNetwork
    trace: Trace
    kpis: ShiftKpis
    shift_minutes: float
    plan_segments: list[PlanSegment]


def release_minutes(index: int, fleet: int, config: SimConfig) -> float:
    waves = max(1, config.release_waves)
    per_wave = math.ceil(fleet / waves)
    return (index // per_wave) * config.wave_gap_min


def _finish(world: World) -> None:
    end = world.shift_minutes
    for leg in world.trace.legs:
        if leg.end is None:
            leg.end = end
            leg.fuel_end_l = leg.fuel_start_l
    for excavator in world.excavators.values():
        if excavator.idle_since is not None:
            excavator.idle_min += end - excavator.idle_since
        if excavator.down_since is not None:
            excavator.down_min += end - excavator.down_since
        world.trace.excavator_idle_min[excavator.id] = round(excavator.idle_min, 2)
        world.trace.excavator_down_min[excavator.id] = round(excavator.down_min, 2)
    for book in world.ramps.values():
        world.trace.occupancy.extend(book.history)


def run_shift(scenario: Scenario, config: SimConfig, network: RoadNetwork | None = None) -> SimResult:
    graph = network or RoadNetwork(scenario.nodes, scenario.roads)
    env = simpy.Environment()
    world = World(env, scenario, config, graph)
    planner = Planner(world)
    dispatcher = SimDispatcher(world, planner)
    for excavator in world.excavators.values():
        env.process(excavator_process(world, planner, excavator))
    fleet = len(world.trucks)
    for index, truck in enumerate(world.trucks.values()):
        env.process(truck_process(world, dispatcher, planner, truck, release_minutes(index, fleet, config)))
    env.process(sampler(world))
    env.run(until=world.shift_minutes)
    _finish(world)
    kpis = compute_kpis(world.trace, world.scenario, world.shift_minutes)
    return SimResult(
        config=config,
        scenario=world.scenario,
        network=graph,
        trace=world.trace,
        kpis=kpis,
        shift_minutes=world.shift_minutes,
        plan_segments=planner.segments(world.shift_minutes),
    )
