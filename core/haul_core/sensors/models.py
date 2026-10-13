"""Sensor readings as typed boundary models. Times are minutes since shift start, positions site metres."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ..scenario.model import PayloadSource

NET_TOLERANCE_T = 0.05


class CameraKind(StrEnum):
    EXCAVATOR_QUEUE = "excavator_queue"
    FUEL_BAY = "fuel_bay"
    INTERSECTION = "intersection"


class GpsFix(BaseModel):
    model_config = ConfigDict(frozen=True)

    truck_id: str
    time_min: float = Field(ge=0)
    x: float
    y: float
    speed_kmh: float = Field(ge=0, le=120)
    heading_deg: float


class QueueCount(BaseModel):
    model_config = ConfigDict(frozen=True)

    camera_id: str
    location_id: str
    kind: CameraKind
    time_min: float = Field(ge=0)
    trucks: int = Field(ge=0)
    confidence: float = Field(ge=0, le=1)


class PayloadRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    ticket_id: str
    truck_id: str
    time_min: float = Field(ge=0)
    gross_t: float = Field(gt=0)
    tare_t: float = Field(gt=0)
    net_t: float = Field(gt=0)
    source: PayloadSource

    @model_validator(mode="after")
    def _net_is_gross_minus_tare(self) -> PayloadRecord:
        if abs(self.gross_t - self.tare_t - self.net_t) > NET_TOLERANCE_T:
            raise ValueError("net weight must equal gross minus tare")
        return self


class FuelReading(BaseModel):
    model_config = ConfigDict(frozen=True)

    truck_id: str
    time_min: float = Field(ge=0)
    litres: float = Field(ge=0)
    percent: float = Field(ge=0, le=100)
