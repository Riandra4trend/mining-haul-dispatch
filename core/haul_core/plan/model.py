"""Inputs and outputs of the upper-stage haulage plan."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum

from ..scenario.model import CoalQuality, Material, QualityBand


class ConstraintKind(StrEnum):
    DIG = "dig"
    DUMP = "dump"
    TRUCKS = "trucks"
    CV_MIN = "cv_min"
    CV_MAX = "cv_max"
    ASH_MAX = "ash_max"
    MIN_FEED = "min_feed"


@dataclass(frozen=True)
class PlanExcavator:
    id: str
    material: Material
    dig_rate_tph: float
    load_minutes: float
    quality: CoalQuality | None = None


@dataclass(frozen=True)
class PlanDestination:
    id: str
    accepts: Material
    capacity_tph: float
    dump_minutes: float
    min_feed_tph: float = 0.0
    blend_target: bool = False


@dataclass(frozen=True)
class PlanInput:
    excavators: tuple[PlanExcavator, ...]
    destinations: tuple[PlanDestination, ...]
    loaded_minutes: Mapping[tuple[str, str], float]
    empty_minutes: Mapping[tuple[str, str], float]
    trucks_available: float
    truck_efficiency: float
    payload_t: float
    band: QualityBand | None = None
    shortfall_penalty: float = 50.0


@dataclass(frozen=True)
class RouteFlow:
    excavator_id: str
    destination_id: str
    tph: float
    trucks: float
    cycle_minutes: float


@dataclass(frozen=True)
class EmptyFlow:
    destination_id: str
    excavator_id: str
    tph: float
    trucks: float


@dataclass(frozen=True)
class BindingConstraint:
    kind: ConstraintKind
    subject: str
    limit: float


@dataclass(frozen=True)
class BlendResult:
    destination_id: str
    tph: float
    cv_kcal_kg: float
    ash_pct: float
    within_band: bool


@dataclass(frozen=True)
class Plan:
    total_tph: float
    routes: tuple[RouteFlow, ...]
    empty_routes: tuple[EmptyFlow, ...]
    excavator_tph: Mapping[str, float]
    destination_tph: Mapping[str, float]
    trucks_available: float
    trucks_effective: float
    trucks_required: float
    binding: tuple[BindingConstraint, ...]
    blend: BlendResult | None
    shortfalls: Mapping[str, float]
    marginal_truck_tph: float | None = None
    notes: tuple[str, ...] = field(default=())

    def rate(self, excavator_id: str) -> float:
        return self.excavator_tph.get(excavator_id, 0.0)

    def route_rate(self, excavator_id: str, destination_id: str) -> float:
        return sum(r.tph for r in self.routes if r.excavator_id == excavator_id and r.destination_id == destination_id)

    def truck_bound(self) -> bool:
        return any(item.kind == ConstraintKind.TRUCKS for item in self.binding)
