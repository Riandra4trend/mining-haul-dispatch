"""Queue counting from a CCTV frame, behind a detector interface that a vision model can implement.

The prototype ships no model: tests use a fake detector, and the synthetic feed counts trucks from
the simulation. A real deployment would implement ``TruckDetector`` with a model trained on site
footage and draw one queue zone per camera.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

Point = tuple[float, float]
TRUCK_LABEL = "haul_truck"


@dataclass(frozen=True)
class Detection:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    label: str

    @property
    def footprint(self) -> Point:
        return ((self.x1 + self.x2) / 2.0, self.y2)


class TruckDetector(Protocol):
    def detect(self, frame: NDArray[np.uint8]) -> Sequence[Detection]: ...


def point_in_polygon(point: Point, polygon: Sequence[Point]) -> bool:
    x, y = point
    inside = False
    for i in range(len(polygon)):
        (x1, y1), (x2, y2) = polygon[i], polygon[(i + 1) % len(polygon)]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


class VisionQueueCounter:
    """Counts trucks whose footprint (bottom centre of the box) stands inside the queue zone."""

    def __init__(self, detector: TruckDetector, zone: Sequence[Point], min_confidence: float = 0.5) -> None:
        self._detector = detector
        self._zone = tuple(zone)
        self._min_confidence = min_confidence

    def count(self, frame: NDArray[np.uint8]) -> int:
        return sum(
            1
            for detection in self._detector.detect(frame)
            if detection.label == TRUCK_LABEL
            and detection.confidence >= self._min_confidence
            and point_in_polygon(detection.footprint, self._zone)
        )
