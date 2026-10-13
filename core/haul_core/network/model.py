"""Haul road network definitions: nodes, roads and drawn areas, in site grid metres (x east, y south)."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class NodeKind(StrEnum):
    EXCAVATOR = "excavator"
    DUMP = "dump"
    STOCKPILE = "stockpile"
    FUEL_BAY = "fuel_bay"
    GO_LINE = "go_line"
    JUNCTION = "junction"
    PASSING_BAY = "passing_bay"
    WEIGHBRIDGE = "weighbridge"


class AreaKind(StrEnum):
    PIT = "pit"
    BENCH = "bench"
    DUMP = "dump"
    STOCKPILE = "stockpile"
    WATER = "water"
    WORKSHOP = "workshop"


class Direction(StrEnum):
    """Travel direction on a single-lane segment: UP climbs, DOWN descends."""

    UP = "up"
    DOWN = "down"


class Node(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    kind: NodeKind
    name: str
    x: float
    y: float
    z: float


class Road(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    a: str
    b: str
    name: str = ""
    speed_limit_loaded_kmh: float = Field(gt=0)
    speed_limit_empty_kmh: float = Field(gt=0)
    single_lane: bool = False
    waypoints: tuple[tuple[float, float], ...] = ()


class Area(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    kind: AreaKind
    name: str
    points: tuple[tuple[float, float], ...]
