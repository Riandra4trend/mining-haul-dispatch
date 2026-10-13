"""Adapters from raw vendor-style messages to typed readings. A malformed message raises a typed error.

Each site's equipment speaks its own format; these parsers stand for that edge. The synthetic
generators in ``synthetic.py`` emit exactly these raw shapes, so the parsing path is exercised end
to end without hardware.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import ValidationError

from ..errors import HaulError
from ..scenario.model import PayloadSource
from .models import CameraKind, FuelReading, GpsFix, PayloadRecord, QueueCount

WEIGHBRIDGE_FIELDS = 6


class SensorMessageError(HaulError):
    code = "invalid_sensor_message"


def _build[T](factory: type[T], fields: Mapping[str, Any], source: str) -> T:
    try:
        return factory(**fields)
    except (ValidationError, TypeError, ValueError) as error:
        raise SensorMessageError(f"invalid {source} message", {"source": source}) from error


def parse_gps(raw: Mapping[str, Any]) -> GpsFix:
    try:
        fields = {
            "truck_id": raw["unit"],
            "time_min": raw["t"],
            "x": raw["e"],
            "y": raw["n"],
            "speed_kmh": raw["spd"],
            "heading_deg": raw["hdg"],
        }
    except KeyError as error:
        raise SensorMessageError("invalid gps message", {"missing": str(error)}) from error
    return _build(GpsFix, fields, "gps")


def parse_queue_count(raw: Mapping[str, Any]) -> QueueCount:
    try:
        fields = {
            "camera_id": raw["cam"],
            "location_id": raw["zone"],
            "kind": CameraKind(raw["kind"]),
            "time_min": raw["t"],
            "trucks": raw["count"],
            "confidence": raw["conf"],
        }
    except (KeyError, ValueError) as error:
        raise SensorMessageError("invalid cctv message", {"detail": str(error)}) from error
    return _build(QueueCount, fields, "cctv")


def parse_weighbridge_line(line: str) -> PayloadRecord:
    parts = [part.strip() for part in line.split(",")]
    if len(parts) != WEIGHBRIDGE_FIELDS:
        raise SensorMessageError("invalid weighbridge line", {"fields": len(parts)})
    ticket, truck, minute, gross, tare, source = parts
    try:
        gross_t, tare_t = float(gross), float(tare)
        fields = {
            "ticket_id": ticket,
            "truck_id": truck,
            "time_min": float(minute),
            "gross_t": gross_t,
            "tare_t": tare_t,
            "net_t": round(gross_t - tare_t, 2),
            "source": PayloadSource(source),
        }
    except ValueError as error:
        raise SensorMessageError("invalid weighbridge line", {"detail": str(error)}) from error
    return _build(PayloadRecord, fields, "weighbridge")


def parse_fuel(raw: Mapping[str, Any], tank_l: float) -> FuelReading:
    try:
        litres = float(raw["lvl"])
        fields = {"truck_id": raw["unit"], "time_min": raw["t"], "litres": litres, "percent": 100.0 * litres / tank_l}
    except (KeyError, ValueError, TypeError) as error:
        raise SensorMessageError("invalid fuel message", {"detail": str(error)}) from error
    return _build(FuelReading, fields, "fuel")
