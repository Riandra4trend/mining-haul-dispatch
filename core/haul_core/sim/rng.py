"""Common random numbers: every source of randomness draws from its own seeded stream.

A stream is keyed by seed, replication, source and entity (an excavator, a truck), so changing the
dispatch policy cannot shift one source's draws onto another: truck DT-107 breaks down at the same
moments, and the k-th load at EX-03 weighs the same, under every policy.
"""

from __future__ import annotations

import math
import zlib
from enum import IntEnum

import numpy as np


class Source(IntEnum):
    LOAD_TIME = 1
    PAYLOAD = 2
    TRAVEL = 3
    DUMP_TIME = 4
    BREAKDOWN = 5
    FUEL = 6
    SENSOR = 7


class Streams:
    def __init__(self, seed: int, replication: int) -> None:
        self._seed = seed
        self._replication = replication
        self._cache: dict[tuple[Source, str], np.random.Generator] = {}

    def get(self, source: Source, key: str) -> np.random.Generator:
        cached = self._cache.get((source, key))
        if cached is None:
            entropy = [self._seed, self._replication, int(source), zlib.crc32(key.encode("utf-8"))]
            cached = np.random.default_rng(np.random.SeedSequence(entropy))
            self._cache[(source, key)] = cached
        return cached


def mean_one_lognormal(rng: np.random.Generator, sigma: float) -> float:
    return float(rng.lognormal(-0.5 * sigma * sigma, sigma)) if sigma > 0 else 1.0


def lognormal_with_mean(rng: np.random.Generator, mean: float, sigma: float) -> float:
    return float(rng.lognormal(math.log(mean) - 0.5 * sigma * sigma, sigma))


def failure_schedule(
    rng: np.random.Generator, mtbf_h: float, repair_mean_min: float, horizon_min: float
) -> list[tuple[float, float]]:
    """Clock times of failures and their repair minutes within the horizon, drawn once per entity."""

    schedule: list[tuple[float, float]] = []
    clock = 0.0
    while True:
        clock += float(rng.exponential(mtbf_h * 60.0))
        if clock >= horizon_min:
            return schedule
        repair = lognormal_with_mean(rng, repair_mean_min, 0.5)
        schedule.append((clock, repair))
        clock += repair
