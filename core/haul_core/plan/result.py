"""Turn the solved flow vector into a ``Plan``: route rates, trucks per route and the coal blend."""

from __future__ import annotations

from collections import defaultdict

import numpy as np
from numpy.typing import NDArray

from .. import messages
from .model import BlendResult, EmptyFlow, Plan, PlanInput, RouteFlow

FLOW_EPSILON = 1e-6


def _round(value: float) -> float:
    return round(value, 6)


def build_plan(
    data: PlanInput,
    x_index: dict[tuple[str, str], int],
    y_index: dict[tuple[str, str], int],
    s_index: dict[str, int],
    flows: NDArray[np.float64],
) -> Plan:
    load = {e.id: e.load_minutes for e in data.excavators}
    dump = {d.id: d.dump_minutes for d in data.destinations}
    routes: list[RouteFlow] = []
    by_excavator: dict[str, float] = defaultdict(float)
    by_destination: dict[str, float] = defaultdict(float)
    for (eid, did), j in x_index.items():
        tph = float(flows[j])
        if tph <= FLOW_EPSILON:
            continue
        cycle_part = load[eid] + data.loaded_minutes[(eid, did)] + dump[did]
        routes.append(RouteFlow(eid, did, _round(tph), _round(tph * cycle_part / (60 * data.payload_t)), cycle_part))
        by_excavator[eid] += tph
        by_destination[did] += tph
    empties: list[EmptyFlow] = []
    for (did, eid), j in y_index.items():
        tph = float(flows[j])
        if tph > FLOW_EPSILON:
            trucks = tph * data.empty_minutes[(did, eid)] / (60 * data.payload_t)
            empties.append(EmptyFlow(did, eid, _round(tph), _round(trucks)))
    trucks_required = sum(r.trucks for r in routes) + sum(e.trucks for e in empties)
    return Plan(
        total_tph=_round(sum(by_excavator.values())),
        routes=tuple(routes),
        empty_routes=tuple(empties),
        excavator_tph={k: _round(v) for k, v in by_excavator.items()},
        destination_tph={k: _round(v) for k, v in by_destination.items()},
        trucks_available=data.trucks_available,
        trucks_effective=_round(data.trucks_available * data.truck_efficiency),
        trucks_required=_round(trucks_required),
        binding=(),
        blend=_blend(data, routes),
        shortfalls={did: _round(float(flows[j])) for did, j in s_index.items() if flows[j] > FLOW_EPSILON},
    )


def _blend(data: PlanInput, routes: list[RouteFlow]) -> BlendResult | None:
    target = next((d for d in data.destinations if d.blend_target), None)
    if target is None or data.band is None:
        return None
    quality = {e.id: e.quality for e in data.excavators}
    feeding = [(r.tph, quality[r.excavator_id]) for r in routes if r.destination_id == target.id]
    tph = sum(t for t, _ in feeding)
    if tph <= FLOW_EPSILON:
        return BlendResult(target.id, 0.0, 0.0, 0.0, False)
    cv = sum(t * q.cv_kcal_kg for t, q in feeding if q) / tph
    ash = sum(t * q.ash_pct for t, q in feeding if q) / tph
    band = data.band
    inside = band.cv_min - 0.5 <= cv <= band.cv_max + 0.5 and ash <= band.ash_max + 0.01
    return BlendResult(target.id, _round(tph), round(cv, 1), round(ash, 2), inside)


def empty_plan(data: PlanInput) -> Plan:
    return Plan(
        total_tph=0.0,
        routes=(),
        empty_routes=(),
        excavator_tph={},
        destination_tph={},
        trucks_available=data.trucks_available,
        trucks_effective=_round(data.trucks_available * data.truck_efficiency),
        trucks_required=0.0,
        binding=(),
        blend=None,
        shortfalls={d.id: d.min_feed_tph for d in data.destinations if d.min_feed_tph > 0},
        notes=(messages.PLAN_NO_EXCAVATOR,),
    )
