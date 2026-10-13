"""Scenario definitions: the pit, its equipment, the fleet and the coal-quality target."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from ..network.model import Area, Node, Road


class Material(StrEnum):
    COAL = "coal"
    OVERBURDEN = "overburden"


class PayloadSource(StrEnum):
    WEIGHBRIDGE = "weighbridge"
    ONBOARD = "onboard"


class CoalQuality(BaseModel):
    model_config = ConfigDict(frozen=True)

    cv_kcal_kg: float = Field(gt=0)
    ash_pct: float = Field(ge=0, le=100)


class QualityBand(BaseModel):
    model_config = ConfigDict(frozen=True)

    cv_min: float
    cv_max: float
    ash_max: float


class ExcavatorSpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    node: str
    material: Material
    dig_rate_tph: float = Field(gt=0)
    quality: CoalQuality | None = None
    payload_mean: float = 1.0
    payload_sd: float = 0.06
    load_cv: float = 0.12
    mtbf_h: float = 30.0
    repair_mean_min: float = 50.0


class DestinationSpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    node: str
    accepts: Material
    capacity_tph: float = Field(gt=0)
    spots: int = Field(ge=1)
    dump_minutes: float = Field(gt=0)
    min_feed_tph: float = 0.0
    blend_target: bool = False
    payload_source: PayloadSource = PayloadSource.ONBOARD


class FleetSpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    count: int = Field(ge=1, le=60)
    payload_t: float = Field(gt=0)
    tare_t: float = Field(gt=0)
    tank_l: float = Field(gt=0)
    id_prefix: str = "DT-"
    first_number: int = 101
    mtbf_h: float = 45.0
    repair_mean_min: float = 60.0

    def truck_ids(self) -> tuple[str, ...]:
        return tuple(f"{self.id_prefix}{self.first_number + i}" for i in range(self.count))


class FuelBaySpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    node: str
    nozzles: int = Field(ge=1)
    setup_min: float = Field(ge=0)
    flow_l_per_min: float = Field(gt=0)

    def service_minutes(self, litres: float) -> float:
        return self.setup_min + max(0.0, litres) / self.flow_l_per_min


class Scenario(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    site: str
    nodes: tuple[Node, ...]
    roads: tuple[Road, ...]
    areas: tuple[Area, ...]
    excavators: tuple[ExcavatorSpec, ...]
    destinations: tuple[DestinationSpec, ...]
    fuel_bay: FuelBaySpec
    fleet: FleetSpec
    go_line: str
    quality_band: QualityBand
    truck_efficiency: float = Field(default=0.85, gt=0, le=1)
    excavator_utilisation: float = Field(default=0.92, gt=0, le=1)
    shift_start_minute: int = 360
    shift_hours: float = 12.0
    timezone_label: str = "WIB"

    def excavator(self, excavator_id: str) -> ExcavatorSpec:
        return next(spec for spec in self.excavators if spec.id == excavator_id)

    def destination(self, destination_id: str) -> DestinationSpec:
        return next(spec for spec in self.destinations if spec.id == destination_id)

    def with_fleet_size(self, count: int) -> Scenario:
        return self.model_copy(update={"fleet": self.fleet.model_copy(update={"count": count})})
