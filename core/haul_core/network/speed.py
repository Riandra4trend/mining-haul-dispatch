"""Truck speed and travel time on a road, from its grade and whether the truck is loaded.

The performance table approximates a rimpull and retarder curve for a 90 tonne class rigid truck:
loaded trucks slow sharply on uphill grades and are held back by the retarder downhill. The posted
speed limit of the road caps the result.
"""

from __future__ import annotations

import numpy as np

GRADE_POINTS_PCT = (-10.0, -8.0, -5.0, -2.0, 0.0, 2.0, 5.0, 8.0, 10.0)
LOADED_KMH = (16.0, 19.0, 26.0, 34.0, 38.0, 30.0, 18.0, 12.0, 10.0)
EMPTY_KMH = (24.0, 27.0, 34.0, 44.0, 48.0, 44.0, 34.0, 26.0, 22.0)
MIN_SPEED_KMH = 3.0
SECONDS_PER_HOUR = 3600.0


def performance_speed_kmh(grade_pct: float, loaded: bool) -> float:
    table = LOADED_KMH if loaded else EMPTY_KMH
    return float(np.interp(grade_pct, GRADE_POINTS_PCT, table))


def travel_speed_kmh(grade_pct: float, loaded: bool, limit_kmh: float) -> float:
    return max(MIN_SPEED_KMH, min(performance_speed_kmh(grade_pct, loaded), limit_kmh))


def traversal_minutes(length_m: float, grade_pct: float, loaded: bool, limit_kmh: float) -> float:
    metres_per_minute = travel_speed_kmh(grade_pct, loaded, limit_kmh) * 1000.0 / 60.0
    return length_m / metres_per_minute
