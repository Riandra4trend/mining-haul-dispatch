"""Replay a simulated shift as if it were happening now.

The shift is simulated once at start-up; the clock maps wall time to a minute of that shift at
``speed`` simulated seconds per real second and loops at the end of the shift. Positions, decisions
and plans are looked up by minute with binary search, and KPIs are cached per simulated minute.
"""

from __future__ import annotations

import bisect
import time
from collections.abc import Callable
from typing import Any, Protocol

from haul_core.scenario.crew import crew_roster
from haul_core.sim.engine import SimResult
from haul_core.sim.kpis import ShiftKpis, compute_kpis
from haul_core.sim.positions import TruckTimeline, timelines
from haul_core.sim.trace import DecisionRecord, PlanRecord

MIN_REPLAY_MINUTE = 1.0
MEMO_LIMIT = 64


class Clock(Protocol):
    def minute(self) -> float: ...


class ReplayClock:
    def __init__(
        self, start_min: float, speed: float, length_min: float, now: Callable[[], float] = time.monotonic
    ) -> None:
        self._now = now
        self._origin = now()
        self._start = start_min
        self._speed = speed
        self._length = length_min

    def minute(self) -> float:
        elapsed_min = (self._now() - self._origin) * self._speed / 60.0
        span = self._length - MIN_REPLAY_MINUTE
        return MIN_REPLAY_MINUTE + (self._start - MIN_REPLAY_MINUTE + elapsed_min) % span


class FixedClock:
    def __init__(self, minute: float) -> None:
        self.at = minute

    def minute(self) -> float:
        return self.at


class LiveReplay:
    def __init__(self, result: SimResult, clock: Clock) -> None:
        self.result = result
        self.clock = clock
        self.scenario = result.scenario
        self.network = result.network
        self.trace = result.trace
        self.timelines: dict[str, TruckTimeline] = timelines(result.trace.legs, result.network)
        self.decisions = sorted(result.trace.decisions, key=lambda record: record.time_min)
        self._decision_times = [record.time_min for record in self.decisions]
        self._by_id = {record.id: record for record in self.decisions}
        self._by_truck: dict[str, list[DecisionRecord]] = {}
        for record in self.decisions:
            self._by_truck.setdefault(record.decision.truck_id, []).append(record)
        self._plan_times = [record.start_min for record in result.trace.plans]
        self._kpis: dict[int, ShiftKpis] = {}
        self._memo: dict[tuple[str, int], dict[str, Any]] = {}
        self.crew = crew_roster(result.scenario.fleet.truck_ids())

    def memo(self, name: str, key: int, build: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        """A report built once per key (a slice of the shift clock), so polling clients share the work."""

        cached = self._memo.get((name, key))
        if cached is None:
            if len(self._memo) >= MEMO_LIMIT:
                self._memo.clear()
            cached = build()
            self._memo[(name, key)] = cached
        return cached

    def now(self) -> float:
        return self.clock.minute()

    def plan_at(self, minute: float) -> PlanRecord:
        index = max(0, bisect.bisect_right(self._plan_times, minute) - 1)
        return self.trace.plans[index]

    def decisions_until(self, minute: float) -> list[DecisionRecord]:
        return self.decisions[: bisect.bisect_right(self._decision_times, minute)]

    def decision(self, decision_id: int, minute: float) -> DecisionRecord | None:
        record = self._by_id.get(decision_id)
        return record if record is not None and record.time_min <= minute else None

    def last_decision(self, truck_id: str, minute: float) -> DecisionRecord | None:
        records = self._by_truck.get(truck_id, [])
        index = bisect.bisect_right([r.time_min for r in records], minute) - 1
        return records[index] if index >= 0 else None

    def kpis_at(self, minute: float) -> ShiftKpis:
        key = int(minute)
        cached = self._kpis.get(key)
        if cached is None:
            cached = compute_kpis(self.trace, self.scenario, self.result.shift_minutes, until_min=float(key))
            self._kpis[key] = cached
        return cached
