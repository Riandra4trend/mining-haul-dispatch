"""Upper-stage linear program: target haulage flow per excavator-to-dump route.

Stage one maximises tonnes per hour (with a penalised shortfall below a destination's minimum feed)
subject to dig rates, dump capacities, truck hours and the coal-quality band. Loaded flows and
empty return flows are separate variables tied by flow conservation, so an empty truck may return to
a different excavator than the one that loaded it. Stage two keeps the stage-one objective and
minimises the trucks the plan needs, so spare trucks become visible instead of being hidden in
long empty hauls.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import linprog

from ..errors import PlanSolveError
from .explain import binding_constraints, plan_notes
from .model import ConstraintKind, Plan, PlanInput
from .result import build_plan, empty_plan

Row = dict[int, float]
TOLERANCE = 1e-7


@dataclass
class LpModel:
    x_index: dict[tuple[str, str], int] = field(default_factory=dict)
    y_index: dict[tuple[str, str], int] = field(default_factory=dict)
    s_index: dict[str, int] = field(default_factory=dict)
    ub_rows: list[Row] = field(default_factory=list)
    ub_rhs: list[float] = field(default_factory=list)
    ub_tags: list[tuple[ConstraintKind, str]] = field(default_factory=list)
    eq_rows: list[Row] = field(default_factory=list)
    truck_row: Row = field(default_factory=dict)

    @property
    def size(self) -> int:
        return len(self.x_index) + len(self.y_index) + len(self.s_index)

    def add_ub(self, row: Row, rhs: float, kind: ConstraintKind, subject: str) -> None:
        self.ub_rows.append(row)
        self.ub_rhs.append(rhs)
        self.ub_tags.append((kind, subject))

    def dense(self, rows: list[Row]) -> NDArray[np.float64]:
        matrix = np.zeros((len(rows), self.size))
        for i, row in enumerate(rows):
            for j, value in row.items():
                matrix[i, j] = value
        return matrix


def build_model(data: PlanInput) -> LpModel:
    model = LpModel()
    working = [e for e in data.excavators if e.dig_rate_tph > 0]
    for e in working:
        for d in data.destinations:
            if d.accepts == e.material:
                model.x_index[(e.id, d.id)] = len(model.x_index)
    offset = len(model.x_index)
    for d in data.destinations:
        for e in working:
            model.y_index[(d.id, e.id)] = offset + len(model.y_index)
    offset += len(model.y_index)
    for d in data.destinations:
        if d.min_feed_tph > 0:
            model.s_index[d.id] = offset + len(model.s_index)
    _add_capacity_rows(model, data)
    _add_truck_row(model, data)
    _add_blend_rows(model, data)
    _add_balance_rows(model, data)
    return model


def _add_capacity_rows(model: LpModel, data: PlanInput) -> None:
    for e in data.excavators:
        row = {j: 1.0 for (eid, _), j in model.x_index.items() if eid == e.id}
        if row:
            model.add_ub(row, e.dig_rate_tph, ConstraintKind.DIG, e.id)
    for d in data.destinations:
        row = {j: 1.0 for (_, did), j in model.x_index.items() if did == d.id}
        if row:
            model.add_ub(row, d.capacity_tph, ConstraintKind.DUMP, d.id)
        if d.id in model.s_index:
            feed = {j: -1.0 for (_, did), j in model.x_index.items() if did == d.id}
            feed[model.s_index[d.id]] = -1.0
            model.add_ub(feed, -d.min_feed_tph, ConstraintKind.MIN_FEED, d.id)


def _add_truck_row(model: LpModel, data: PlanInput) -> None:
    per_tonne_hour = 1.0 / (60.0 * data.payload_t)
    load = {e.id: e.load_minutes for e in data.excavators}
    dump = {d.id: d.dump_minutes for d in data.destinations}
    for (eid, did), j in model.x_index.items():
        model.truck_row[j] = (load[eid] + data.loaded_minutes[(eid, did)] + dump[did]) * per_tonne_hour
    for (did, eid), j in model.y_index.items():
        model.truck_row[j] = data.empty_minutes[(did, eid)] * per_tonne_hour
    model.add_ub(model.truck_row, data.trucks_available * data.truck_efficiency, ConstraintKind.TRUCKS, "fleet")


def _add_blend_rows(model: LpModel, data: PlanInput) -> None:
    if data.band is None:
        return
    band = data.band
    quality = {e.id: e.quality for e in data.excavators}
    for d in data.destinations:
        if not d.blend_target:
            continue
        cells = [(j, quality[eid]) for (eid, did), j in model.x_index.items() if did == d.id]
        if not cells:
            continue
        if any(q is None for _, q in cells):
            raise PlanSolveError(f"every face feeding {d.id} needs a coal quality", {"destination": d.id})
        rows = (
            (ConstraintKind.CV_MIN, {j: -(q.cv_kcal_kg - band.cv_min) for j, q in cells if q}),
            (ConstraintKind.CV_MAX, {j: -(band.cv_max - q.cv_kcal_kg) for j, q in cells if q}),
            (ConstraintKind.ASH_MAX, {j: -(band.ash_max - q.ash_pct) for j, q in cells if q}),
        )
        for kind, row in rows:
            model.add_ub(row, 0.0, kind, d.id)


def _add_balance_rows(model: LpModel, data: PlanInput) -> None:
    for e in data.excavators:
        row: Row = {j: 1.0 for (_, eid), j in model.y_index.items() if eid == e.id}
        row.update({j: -1.0 for (eid, _), j in model.x_index.items() if eid == e.id})
        if row:
            model.eq_rows.append(row)
    for d in data.destinations:
        row = {j: 1.0 for (_, did), j in model.x_index.items() if did == d.id}
        row.update({j: -1.0 for (did, _), j in model.y_index.items() if did == d.id})
        if row:
            model.eq_rows.append(row)


def _objective(model: LpModel, data: PlanInput) -> NDArray[np.float64]:
    c = np.zeros(model.size)
    for j in model.x_index.values():
        c[j] = -1.0
    for j in model.s_index.values():
        c[j] = data.shortfall_penalty
    return c


def _solve(
    c: NDArray[np.float64], a_ub: NDArray[np.float64], b_ub: NDArray[np.float64], model: LpModel
) -> NDArray[np.float64]:
    a_eq = model.dense(model.eq_rows) if model.eq_rows else None
    b_eq = np.zeros(len(model.eq_rows)) if model.eq_rows else None
    result = linprog(c, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    if result.status != 0:
        raise PlanSolveError("the haulage plan could not be solved", {"status": int(result.status)})
    return np.asarray(result.x, dtype=np.float64)


def solve_flows(data: PlanInput) -> tuple[LpModel, NDArray[np.float64]]:
    model = build_model(data)
    c = _objective(model, data)
    a_ub = model.dense(model.ub_rows)
    b_ub = np.asarray(model.ub_rhs, dtype=np.float64)
    first = _solve(c, a_ub, b_ub, model)
    best = float(c @ first)
    truck_vector = model.dense([model.truck_row])[0]
    a_keep = np.vstack([a_ub, c])
    b_keep = np.append(b_ub, best + TOLERANCE * max(1.0, abs(best)))
    second = _solve(truck_vector, a_keep, b_keep, model)
    return model, second


def total_tonnes(data: PlanInput) -> float:
    model, flows = solve_flows(data)
    return float(sum(flows[j] for j in model.x_index.values()))


def solve_plan(data: PlanInput, with_marginal: bool = True) -> Plan:
    if not any(e.dig_rate_tph > 0 for e in data.excavators):
        return empty_plan(data)
    model, flows = solve_flows(data)
    plan = build_plan(data, model.x_index, model.y_index, model.s_index, flows)
    binding = binding_constraints(model.ub_rows, model.ub_rhs, model.ub_tags, flows)
    marginal = None
    if with_marginal:
        more = replace(data, trucks_available=data.trucks_available + 1)
        marginal = max(0.0, total_tonnes(more) - plan.total_tph)
    plan = replace(plan, binding=binding, marginal_truck_tph=marginal)
    return replace(plan, notes=plan_notes(plan))
