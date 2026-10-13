"""Everything a simulated shift records: truck legs, decisions, loads, plans, equipment and samples."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum

from ..dispatch.model import Decision
from ..network.model import Direction
from ..plan.model import Plan
from ..scenario.model import PayloadSource
from ..traffic.reservations import Occupancy


class Activity(StrEnum):
    TRAVEL_EMPTY = "travel_empty"
    TRAVEL_LOADED = "travel_loaded"
    QUEUE_LOAD = "queue_load"
    LOADING = "loading"
    QUEUE_DUMP = "queue_dump"
    DUMPING = "dumping"
    QUEUE_FUEL = "queue_fuel"
    FUELLING = "fuelling"
    RAMP_WAIT = "ramp_wait"
    WAITING = "waiting"
    DOWN = "down"


@dataclass
class Leg:
    truck_id: str
    start: float
    end: float | None
    activity: Activity
    src: str
    dst: str
    road_id: str | None
    loaded: bool
    fuel_start_l: float
    fuel_end_l: float | None = None


@dataclass(frozen=True)
class DecisionRecord:
    id: int
    time_min: float
    node: str
    fuel_pct: float
    decision: Decision


@dataclass(frozen=True)
class LoadRecord:
    ticket_id: str
    truck_id: str
    excavator_id: str
    destination_id: str
    loaded_at: float
    dumped_at: float
    net_t: float
    source: PayloadSource


@dataclass(frozen=True)
class PlanRecord:
    start_min: float
    trigger: str
    plan: Plan


@dataclass(frozen=True)
class EquipmentEvent:
    time_min: float
    equipment_id: str
    is_truck: bool
    up: bool


@dataclass(frozen=True)
class RefuelRecord:
    truck_id: str
    arrived: float
    started: float
    ended: float
    litres: float

    @property
    def wait_min(self) -> float:
        return self.started - self.arrived


@dataclass(frozen=True)
class RampStop:
    """A truck that waited to enter a single-lane segment; ``on_grade`` marks a loaded truck held mid-climb."""

    truck_id: str
    segment_id: str
    time_min: float
    wait_min: float
    loaded: bool
    direction: Direction
    on_grade: bool = False


@dataclass(frozen=True)
class MinuteSample:
    minute: int
    excavator_queue: dict[str, int]
    excavator_state: dict[str, str]
    dump_queue: dict[str, int]
    fuel_queue: int
    tonnes: float
    activities: dict[str, int]


@dataclass
class Trace:
    legs: list[Leg] = field(default_factory=list)
    decisions: list[DecisionRecord] = field(default_factory=list)
    loads: list[LoadRecord] = field(default_factory=list)
    plans: list[PlanRecord] = field(default_factory=list)
    equipment: list[EquipmentEvent] = field(default_factory=list)
    refuels: list[RefuelRecord] = field(default_factory=list)
    ramp_stops: list[RampStop] = field(default_factory=list)
    samples: list[MinuteSample] = field(default_factory=list)
    occupancy: list[Occupancy] = field(default_factory=list)
    queue_minutes: dict[str, float] = field(default_factory=dict)
    excavator_idle_min: dict[str, float] = field(default_factory=dict)
    excavator_down_min: dict[str, float] = field(default_factory=dict)

    def open_leg(self, leg: Leg) -> int:
        self.legs.append(leg)
        return len(self.legs) - 1

    def close_leg(self, index: int, end: float, fuel_l: float) -> None:
        leg = self.legs[index]
        leg.end = end
        leg.fuel_end_l = fuel_l

    def add_queue(self, truck_id: str, minutes: float) -> None:
        self.queue_minutes[truck_id] = self.queue_minutes.get(truck_id, 0.0) + minutes
