"""Single-lane ramp segments booked as time windows, so opposing trucks never share one.

Two layers keep the invariant. Bookings plan ahead: a window is granted only where it clears every
opposing window by ``clearance_min``, and same-direction trucks keep ``headway_min`` apart. The entry
gate enforces it physically: ``enter`` refuses a truck while an opposing truck is still on the
segment, whatever the bookings say, so a late or slow truck cannot break the rule.

A loaded truck climbing may displace opposing bookings that have not entered yet; the displaced
trucks are rebooked after it and wait at the passing bay or the crest instead of making the loaded
truck stop on the grade.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import count

from ..errors import SafetyViolationError
from ..network.model import Direction

EPSILON = 1e-9


@dataclass(frozen=True)
class Booking:
    booking_id: int
    truck_id: str
    direction: Direction
    start: float
    end: float
    loaded: bool
    priority: bool

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass(frozen=True)
class Occupancy:
    segment_id: str
    truck_id: str
    direction: Direction
    entered: float
    left: float
    loaded: bool


@dataclass(frozen=True)
class BookingResult:
    booking: Booking
    bumped: tuple[Booking, ...]


class SegmentBook:
    def __init__(self, segment_id: str, clearance_min: float = 0.25, headway_min: float = 0.3) -> None:
        self.segment_id = segment_id
        self.clearance_min = clearance_min
        self.headway_min = headway_min
        self._bookings: dict[str, Booking] = {}
        self._occupants: dict[str, tuple[Direction, float, bool]] = {}
        self._ids = count(1)
        self.history: list[Occupancy] = []

    @property
    def bookings(self) -> tuple[Booking, ...]:
        return tuple(sorted(self._bookings.values(), key=lambda b: b.start))

    def booking_of(self, truck_id: str) -> Booking | None:
        return self._bookings.get(truck_id)

    def occupants(self) -> dict[str, Direction]:
        return {truck: state[0] for truck, state in self._occupants.items()}

    def is_active(self, truck_id: str) -> bool:
        return truck_id in self._occupants

    def is_clear(self, direction: Direction) -> bool:
        return all(state[0] == direction for state in self._occupants.values())

    def _forbidden(self, direction: Direction, duration: float, ignore: str) -> list[tuple[float, float]]:
        spans: list[tuple[float, float]] = []
        for other in self._bookings.values():
            if other.truck_id == ignore:
                continue
            if other.direction != direction:
                spans.append((other.start - self.clearance_min - duration, other.end + self.clearance_min))
            else:
                spans.append((other.start - self.headway_min, other.start + self.headway_min))
        return sorted(spans)

    def earliest_start(self, direction: Direction, earliest: float, duration: float, truck_id: str = "") -> float:
        start = earliest
        spans = self._forbidden(direction, duration, truck_id)
        moved = True
        while moved:
            moved = False
            for low, high in spans:
                if low + EPSILON < start < high - EPSILON:
                    start = high
                    moved = True
        return start

    def _conflicts(self, direction: Direction, start: float, end: float) -> list[Booking]:
        return [
            b
            for b in self._bookings.values()
            if b.direction != direction
            and b.start - self.clearance_min < end - EPSILON
            and start + EPSILON < b.end + self.clearance_min
        ]

    def _add(
        self, truck_id: str, direction: Direction, start: float, duration: float, loaded: bool, priority: bool
    ) -> Booking:
        booking = Booking(next(self._ids), truck_id, direction, start, start + duration, loaded, priority)
        self._bookings[truck_id] = booking
        return booking

    def book(
        self,
        truck_id: str,
        direction: Direction,
        earliest: float,
        duration: float,
        loaded: bool,
        priority_rule: bool,
    ) -> BookingResult:
        self._bookings.pop(truck_id, None)
        priority = priority_rule and loaded and direction == Direction.UP
        if priority:
            conflicts = self._conflicts(direction, earliest, earliest + duration)
            movable = all(not self.is_active(b.truck_id) and not b.priority for b in conflicts)
            if conflicts and movable:
                return self._book_with_bump(truck_id, direction, earliest, duration, conflicts)
        start = self.earliest_start(direction, earliest, duration, truck_id)
        return BookingResult(self._add(truck_id, direction, start, duration, loaded, priority), ())

    def _book_with_bump(
        self, truck_id: str, direction: Direction, earliest: float, duration: float, conflicts: list[Booking]
    ) -> BookingResult:
        for other in conflicts:
            del self._bookings[other.truck_id]
        start = self.earliest_start(direction, earliest, duration, truck_id)
        own = self._add(truck_id, direction, start, duration, True, True)
        bumped: list[Booking] = []
        for other in sorted(conflicts, key=lambda b: b.start):
            moved_start = self.earliest_start(other.direction, other.start, other.duration, other.truck_id)
            moved = replace(other, start=moved_start, end=moved_start + other.duration)
            self._bookings[other.truck_id] = moved
            bumped.append(moved)
        return BookingResult(own, tuple(bumped))

    def cancel(self, truck_id: str) -> None:
        if not self.is_active(truck_id):
            self._bookings.pop(truck_id, None)

    def enter(self, truck_id: str, direction: Direction, now: float, loaded: bool) -> None:
        if not self.is_clear(direction):
            raise SafetyViolationError(
                f"{truck_id} would meet opposing traffic on {self.segment_id}",
                {"segment": self.segment_id, "truck": truck_id, "time_min": now},
            )
        self._occupants[truck_id] = (direction, now, loaded)
        booking = self._bookings.get(truck_id)
        if booking is not None and booking.start != now:
            self._bookings[truck_id] = replace(booking, start=now, end=now + booking.duration)

    def leave(self, truck_id: str, now: float) -> Occupancy:
        direction, entered, loaded = self._occupants.pop(truck_id)
        self._bookings.pop(truck_id, None)
        occupancy = Occupancy(self.segment_id, truck_id, direction, entered, now, loaded)
        self.history.append(occupancy)
        return occupancy

    def purge(self, now: float, grace_min: float) -> None:
        stale = [truck for truck, b in self._bookings.items() if b.end + grace_min < now and not self.is_active(truck)]
        for truck in stale:
            del self._bookings[truck]


def opposing_overlaps(history: list[Occupancy]) -> list[tuple[Occupancy, Occupancy]]:
    """Every pair of opposite-direction occupancies of one segment that overlap in time."""

    found: list[tuple[Occupancy, Occupancy]] = []
    ordered = sorted(history, key=lambda o: o.entered)
    for i, first in enumerate(ordered):
        for second in ordered[i + 1 :]:
            if second.entered >= first.left:
                break
            if second.segment_id == first.segment_id and second.direction != first.direction:
                found.append((first, second))
    return found
