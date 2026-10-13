"""Shift KPIs from a trace, for the whole shift or up to any minute of it (the live dashboard)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import StrEnum

from ..network.model import Direction
from ..payload.policy import evaluate
from ..scenario.model import Material, Scenario
from .trace import Activity, LoadRecord, Trace

QUEUE_ACTIVITIES = frozenset({Activity.QUEUE_LOAD, Activity.QUEUE_DUMP})


class Kpi(StrEnum):
    TONNES_PER_HOUR = "tonnes_per_hour"
    EXCAVATOR_IDLE_PCT = "excavator_idle_pct"
    QUEUE_MIN_PER_TRUCK = "queue_min_per_truck"
    FUEL_BAY_WAIT_MIN = "fuel_bay_wait_min"
    PAYLOAD_OVER_110_PCT = "payload_over_110_pct"
    LOADED_RAMP_STOPS = "loaded_ramp_stops"
    COAL_IN_BAND_PCT = "coal_in_band_pct"


@dataclass(frozen=True)
class ShiftKpis:
    hours: float
    tonnes: float
    tonnes_per_hour: float
    coal_tph: float
    overburden_tph: float
    loads: int
    excavator_idle_pct: float
    queue_min_per_truck: float
    fuel_bay_wait_min: float
    fuel_bay_max_queue: int
    refuels: int
    payload_mean_pct: float
    payload_over_110_pct: float
    payload_over_120: int
    loaded_ramp_stops: int
    ramp_wait_min: float
    blend_cv: float | None
    blend_ash: float | None
    coal_in_band_pct: float
    decisions: int

    def value(self, kpi: Kpi) -> float:
        return float(getattr(self, kpi.value))

    def as_dict(self) -> dict[str, float | int | None]:
        return asdict(self)


def _overlap(start: float, end: float | None, until: float) -> float:
    return max(0.0, min(end if end is not None else until, until) - start)


def _idle_pct(trace: Trace, until: float) -> float:
    samples = [s for s in trace.samples if s.minute < until]
    working = sum(1 for s in samples for state in s.excavator_state.values() if state != "down")
    idle = sum(1 for s in samples for state in s.excavator_state.values() if state == "idle")
    return 100.0 * idle / working if working else 0.0


def _blend(loads: list[LoadRecord], scenario: Scenario) -> tuple[float | None, float | None]:
    target = next((d.id for d in scenario.destinations if d.blend_target), None)
    quality = {e.id: e.quality for e in scenario.excavators}
    feed = [(load.net_t, quality.get(load.excavator_id)) for load in loads if load.destination_id == target]
    feed = [(t, q) for t, q in feed if q is not None]
    total = sum(t for t, _ in feed)
    if total <= 0:
        return None, None
    cv = sum(t * q.cv_kcal_kg for t, q in feed if q) / total
    ash = sum(t * q.ash_pct for t, q in feed if q) / total
    return round(cv, 1), round(ash, 2)


def _coal_in_band_pct(loads: list[LoadRecord], scenario: Scenario) -> float:
    """Share of coal tonnes delivered in clock hours whose blend at the stockpile sat inside the band."""

    hours: dict[int, list[LoadRecord]] = {}
    for load in loads:
        hours.setdefault(int(load.dumped_at // 60), []).append(load)
    band = scenario.quality_band
    total = inside = 0.0
    for hour_loads in hours.values():
        cv, ash = _blend(hour_loads, scenario)
        tonnes = sum(load.net_t for load in hour_loads)
        total += tonnes
        if cv is not None and ash is not None and band.cv_min <= cv <= band.cv_max and ash <= band.ash_max:
            inside += tonnes
    return 100.0 * inside / total if total else 100.0


def compute_kpis(trace: Trace, scenario: Scenario, shift_minutes: float, until_min: float | None = None) -> ShiftKpis:
    until = shift_minutes if until_min is None else min(until_min, shift_minutes)
    hours = max(until, 1e-9) / 60.0
    loads = [load for load in trace.loads if load.dumped_at <= until]
    material = {e.id: e.material for e in scenario.excavators}
    coal = sum(load.net_t for load in loads if material.get(load.excavator_id) == Material.COAL)
    tonnes = sum(load.net_t for load in loads)
    queue = sum(
        _overlap(leg.start, leg.end, until)
        for leg in trace.legs
        if leg.activity in QUEUE_ACTIVITIES and leg.start < until
    )
    refuels = [r for r in trace.refuels if r.started <= until]
    stops = [s for s in trace.ramp_stops if s.time_min <= until]
    ramp_wait = sum(
        _overlap(leg.start, leg.end, until)
        for leg in trace.legs
        if leg.activity == Activity.RAMP_WAIT and leg.start < until
    )
    report = evaluate([load.net_t for load in loads], scenario.fleet.payload_t)
    cv, ash = _blend(loads, scenario)
    target = next((d.id for d in scenario.destinations if d.blend_target), None)
    blend_loads = [load for load in loads if load.destination_id == target]
    return ShiftKpis(
        hours=round(hours, 3),
        tonnes=round(tonnes, 1),
        tonnes_per_hour=round(tonnes / hours, 1),
        coal_tph=round(coal / hours, 1),
        overburden_tph=round((tonnes - coal) / hours, 1),
        loads=len(loads),
        excavator_idle_pct=round(_idle_pct(trace, until), 2),
        queue_min_per_truck=round(queue / scenario.fleet.count, 2),
        fuel_bay_wait_min=round(sum(r.wait_min for r in refuels) / len(refuels), 2) if refuels else 0.0,
        fuel_bay_max_queue=max((s.fuel_queue for s in trace.samples if s.minute < until), default=0),
        refuels=len(refuels),
        payload_mean_pct=report.mean_pct,
        payload_over_110_pct=report.share_over_110_pct,
        payload_over_120=report.count_over_120,
        loaded_ramp_stops=sum(1 for s in stops if s.loaded and s.direction == Direction.UP and s.on_grade),
        ramp_wait_min=round(ramp_wait, 2),
        blend_cv=cv,
        blend_ash=ash,
        coal_in_band_pct=round(_coal_in_band_pct(blend_loads, scenario), 2),
        decisions=sum(1 for d in trace.decisions if d.time_min <= until),
    )
