"""Explain a plan: which constraints bind and what that means in plain words."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from .. import messages
from .model import BindingConstraint, ConstraintKind, Plan

BINDING_TOLERANCE = 1e-6

_TEMPLATES: dict[ConstraintKind, str] = {
    ConstraintKind.DIG: messages.PLAN_DIG_BOUND,
    ConstraintKind.DUMP: messages.PLAN_DUMP_BOUND,
    ConstraintKind.CV_MIN: messages.PLAN_CV_MIN,
    ConstraintKind.CV_MAX: messages.PLAN_CV_MAX,
    ConstraintKind.ASH_MAX: messages.PLAN_ASH_MAX,
    ConstraintKind.MIN_FEED: messages.PLAN_MIN_FEED,
}


def binding_constraints(
    rows: Sequence[dict[int, float]],
    rhs: Sequence[float],
    tags: Sequence[tuple[ConstraintKind, str]],
    flows: NDArray[np.float64],
) -> tuple[BindingConstraint, ...]:
    found: list[BindingConstraint] = []
    for row, limit, (kind, subject) in zip(rows, rhs, tags, strict=True):
        if not row or all(abs(float(flows[j])) < 1e-9 for j in row):
            continue
        terms = [coef * float(flows[j]) for j, coef in row.items()]
        scale = max(1.0, abs(limit), sum(abs(term) for term in terms))
        if limit - sum(terms) <= BINDING_TOLERANCE * scale:
            found.append(BindingConstraint(kind, subject, abs(limit)))
    return tuple(found)


def plan_notes(plan: Plan) -> tuple[str, ...]:
    notes = [
        messages.PLAN_TOTAL.format(tph=plan.total_tph, required=plan.trucks_required, effective=plan.trucks_effective)
    ]
    if plan.truck_bound() and plan.marginal_truck_tph is None:
        notes.append(messages.PLAN_TRUCK_BOUND_PLAIN)
    elif plan.truck_bound():
        notes.append(messages.PLAN_TRUCK_BOUND.format(marginal=plan.marginal_truck_tph))
    else:
        notes.append(messages.PLAN_SPARE_TRUCKS.format(spare=plan.trucks_effective - plan.trucks_required))
    for item in plan.binding:
        template = _TEMPLATES.get(item.kind)
        short = item.kind == ConstraintKind.MIN_FEED and item.subject in plan.shortfalls
        if template and not short:
            notes.append(template.format(subject=item.subject, limit=item.limit))
    for subject, tph in plan.shortfalls.items():
        notes.append(messages.PLAN_SHORTFALL.format(subject=subject, tph=tph))
    if plan.blend is not None:
        if plan.blend.tph > 0:
            notes.append(
                messages.PLAN_BLEND.format(
                    subject=plan.blend.destination_id, cv=plan.blend.cv_kcal_kg, ash=plan.blend.ash_pct
                )
            )
        else:
            notes.append(messages.PLAN_BLEND_OUTSIDE.format(subject=plan.blend.destination_id))
    return tuple(notes)
