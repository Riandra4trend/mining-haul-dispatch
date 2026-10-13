"""The simulated pit: equipment runtimes, ramps, random streams and the trace, built from a scenario."""

from __future__ import annotations

import simpy

from ..fuel.policy import FuelPolicy, idle_litres
from ..network.graph import RoadNetwork
from ..scenario.model import Material, Scenario
from ..traffic.reservations import SegmentBook
from .config import SimConfig
from .rng import Source, Streams, failure_schedule
from .runtime import DestinationRuntime, ExcavatorRuntime, FuelBayRuntime, TruckRuntime
from .trace import Activity, Leg, Trace

INITIAL_FUEL_RANGE = (0.25, 0.92)


class World:
    def __init__(self, env: simpy.Environment, scenario: Scenario, config: SimConfig, network: RoadNetwork) -> None:
        self.env = env
        self.config = config
        self.traits = config.traits
        self.scenario = scenario if config.trucks is None else scenario.with_fleet_size(config.trucks)
        self.network = network
        self.shift_minutes = 60.0 * (config.shift_hours or scenario.shift_hours)
        self.streams = Streams(config.seed, config.replication)
        self.trace = Trace()
        self.fuel_policy = FuelPolicy(self.traits.fuel_mode)
        payload = self.scenario.fleet.payload_t
        self.excavators = {
            spec.id: ExcavatorRuntime(spec, 60.0 * payload / spec.dig_rate_tph) for spec in self.scenario.excavators
        }
        self.destinations = {
            spec.id: DestinationRuntime(spec, simpy.Resource(env, capacity=spec.spots))
            for spec in self.scenario.destinations
        }
        bay = self.scenario.fuel_bay
        self.fuel_bay = FuelBayRuntime(bay, simpy.Resource(env, capacity=bay.nozzles))
        self.ramps = {road.id: SegmentBook(road.id) for road in network.single_lane_roads}
        self.gates: dict[str, simpy.Event] = {road_id: env.event() for road_id in self.ramps}
        self.trucks = {truck_id: self._truck(truck_id) for truck_id in self.scenario.fleet.truck_ids()}
        self._excavator_failures: dict[str, list[tuple[float, float]]] = {}
        self.tonnes = 0.0
        self._tickets = 0

    def _truck(self, truck_id: str) -> TruckRuntime:
        fleet = self.scenario.fleet
        fuel = float(self.streams.get(Source.FUEL, truck_id).uniform(*INITIAL_FUEL_RANGE)) * fleet.tank_l
        failures = []
        if self.config.breakdowns:
            rng = self.streams.get(Source.BREAKDOWN, truck_id)
            failures = failure_schedule(rng, fleet.mtbf_h, fleet.repair_mean_min, self.shift_minutes)
        return TruckRuntime(truck_id, self.scenario.go_line, fuel, failures)

    def excavator_failures(self, excavator_id: str) -> list[tuple[float, float]]:
        """The excavator's breakdowns for the shift, drawn once so every caller sees the same schedule."""

        if not self.config.breakdowns:
            return []
        if excavator_id not in self._excavator_failures:
            spec = self.excavators[excavator_id].spec
            rng = self.streams.get(Source.BREAKDOWN, excavator_id)
            schedule = failure_schedule(rng, spec.mtbf_h, spec.repair_mean_min, self.shift_minutes)
            self._excavator_failures[excavator_id] = schedule
        return list(self._excavator_failures[excavator_id])

    @property
    def now(self) -> float:
        return float(self.env.now)

    def fuel_pct(self, truck: TruckRuntime) -> float:
        return 100.0 * truck.fuel_l / self.scenario.fleet.tank_l

    def open_gate(self, road_id: str) -> None:
        gate = self.gates[road_id]
        self.gates[road_id] = self.env.event()
        gate.succeed()

    def stay(self, truck: TruckRuntime, activity: Activity) -> int:
        truck.activity = activity.value
        leg = Leg(truck.id, self.now, None, activity, truck.node, truck.node, None, truck.loaded, truck.fuel_l)
        truck.open_leg = self.trace.open_leg(leg)
        return truck.open_leg

    def leave(self, truck: TruckRuntime, index: int, idle: bool = True) -> None:
        leg = self.trace.legs[index]
        if idle:
            truck.fuel_l = max(0.0, truck.fuel_l - idle_litres(self.now - leg.start))
        self.trace.close_leg(index, self.now, truck.fuel_l)
        if truck.open_leg == index:
            truck.open_leg = None

    def next_ticket(self) -> str:
        self._tickets += 1
        return f"WB-{self._tickets:05d}"

    def materials_by_distance(self, node: str, material: Material) -> list[str]:
        faces = [e for e in self.excavators.values() if e.spec.material == material]
        faces.sort(key=lambda e: self.network.minutes(node, e.spec.node, loaded=False))
        return [e.id for e in faces]

    def trucks_up(self) -> int:
        return sum(1 for truck in self.trucks.values() if not truck.down)
