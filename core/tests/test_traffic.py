from __future__ import annotations

import pytest
from haul_core.errors import SafetyViolationError
from haul_core.network.model import Direction
from haul_core.traffic.reservations import Booking, SegmentBook, opposing_overlaps
from hypothesis import given, settings
from hypothesis import strategies as st

UP, DOWN = Direction.UP, Direction.DOWN
CLEARANCE = 0.25


def conflicting_pairs(bookings: tuple[Booking, ...]) -> list[tuple[Booking, Booking]]:
    pairs = []
    for i, first in enumerate(bookings):
        for second in bookings[i + 1 :]:
            if first.direction == second.direction:
                continue
            gap_ok = first.end + CLEARANCE <= second.start + 1e-9 or second.end + CLEARANCE <= first.start + 1e-9
            if not gap_ok:
                pairs.append((first, second))
    return pairs


def test_an_opposing_request_is_pushed_past_the_first_window_and_clearance():
    book = SegmentBook("CU-1", clearance_min=CLEARANCE)
    first = book.book("T1", DOWN, earliest=10.0, duration=1.0, loaded=False, priority_rule=False).booking
    second = book.book("T2", UP, earliest=10.5, duration=1.5, loaded=True, priority_rule=False).booking
    assert first.start == 10.0
    assert second.start == pytest.approx(11.25)


def test_same_direction_trucks_may_follow_at_headway():
    book = SegmentBook("CU-1", headway_min=0.3)
    book.book("T1", UP, 10.0, 1.5, loaded=True, priority_rule=False)
    follower = book.book("T2", UP, 10.1, 1.5, loaded=True, priority_rule=False).booking
    assert follower.start == pytest.approx(10.3)


def test_a_loaded_climb_displaces_a_waiting_empty_descent():
    book = SegmentBook("CU-1", clearance_min=CLEARANCE)
    book.book("EMPTY", DOWN, 10.0, 1.0, loaded=False, priority_rule=True)
    result = book.book("LOADED", UP, 10.2, 1.5, loaded=True, priority_rule=True)
    assert result.booking.start == pytest.approx(10.2)
    assert [b.truck_id for b in result.bumped] == ["EMPTY"]
    assert result.bumped[0].start == pytest.approx(10.2 + 1.5 + CLEARANCE)
    assert not conflicting_pairs(book.bookings)


def test_priority_never_displaces_a_truck_already_on_the_segment():
    book = SegmentBook("CU-1", clearance_min=CLEARANCE)
    book.book("EMPTY", DOWN, 10.0, 1.0, loaded=False, priority_rule=True)
    book.enter("EMPTY", DOWN, now=10.0, loaded=False)
    result = book.book("LOADED", UP, 10.2, 1.5, loaded=True, priority_rule=True)
    assert result.bumped == ()
    assert result.booking.start == pytest.approx(11.25)


def test_without_the_priority_rule_first_come_is_first_served():
    book = SegmentBook("CU-1", clearance_min=CLEARANCE)
    book.book("EMPTY", DOWN, 10.0, 1.0, loaded=False, priority_rule=False)
    result = book.book("LOADED", UP, 10.2, 1.5, loaded=True, priority_rule=False)
    assert result.bumped == ()
    assert result.booking.start == pytest.approx(11.25)


def test_the_entry_gate_refuses_opposing_traffic_whatever_the_bookings_say():
    book = SegmentBook("CU-1")
    book.enter("T1", UP, now=5.0, loaded=True)
    assert not book.is_clear(DOWN)
    with pytest.raises(SafetyViolationError):
        book.enter("T2", DOWN, now=5.5, loaded=False)
    book.leave("T1", now=6.4)
    assert book.is_clear(DOWN)
    book.enter("T2", DOWN, now=6.4, loaded=False)
    assert opposing_overlaps(book.history) == []


def test_overlap_detector_finds_a_violation_in_a_history():
    book = SegmentBook("CU-1")
    book.enter("T1", UP, 1.0, loaded=True)
    book.leave("T1", 3.0)
    book.history.append(book.history[0].__class__("CU-1", "T2", DOWN, 2.0, 2.5, False))
    assert len(opposing_overlaps(book.history)) == 1


def test_stale_bookings_expire_and_cancel_keeps_active_trucks():
    book = SegmentBook("CU-1")
    book.book("GONE", UP, 1.0, 1.0, loaded=True, priority_rule=False)
    book.book("HERE", DOWN, 5.0, 1.0, loaded=False, priority_rule=False)
    book.enter("HERE", DOWN, 5.0, loaded=False)
    book.purge(now=10.0, grace_min=2.0)
    book.cancel("HERE")
    assert [b.truck_id for b in book.bookings] == ["HERE"]


operation = st.tuples(
    st.sampled_from(["T1", "T2", "T3", "T4", "T5", "T6"]),
    st.sampled_from([UP, DOWN]),
    st.floats(min_value=0.0, max_value=30.0, allow_nan=False),
    st.floats(min_value=0.2, max_value=3.0, allow_nan=False),
    st.booleans(),
    st.booleans(),
)


@settings(max_examples=300, deadline=None)
@given(st.lists(operation, min_size=1, max_size=40))
def test_bookings_never_overlap_in_opposite_directions(operations):
    book = SegmentBook("CU-1", clearance_min=CLEARANCE)
    for truck, direction, earliest, duration, loaded, priority_rule in operations:
        result = book.book(truck, direction, earliest, duration, loaded, priority_rule)
        assert result.booking.start >= earliest - 1e-9
        assert not conflicting_pairs(book.bookings)
