"""Assign empty trucks to excavators: the face furthest behind its planned flow, net of getting there.

``behind`` is measured in minutes of planned digging: the tonnes the plans so far asked of the face
minus the tonnes loaded or committed, divided by the current planned rate, and capped at
``MAX_BEHIND_MIN`` so a face back from a breakdown cannot hog the fleet to catch up. A truck is
worth most where that gap is largest after the minutes it needs to start loading there.

Being ahead of plan is not penalised: when every face is on plan, a spare truck goes where it can
start loading soonest, which keeps excavators busy instead of holding production down to the plan.
Trucks that decide at the same moment are matched jointly with the Hungarian method, so the first
truck cannot take the nearest needy face and leave the next a long empty haul.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from scipy.optimize import linear_sum_assignment

from .. import messages
from .model import Candidate, Decision, DecisionKind, DecisionMethod, DispatchContext, ExcavatorView, TruckRequest

MIN_PLANNED_TPH = 1e-6
MAX_BEHIND_MIN = 30.0


def eligible(context: DispatchContext) -> tuple[ExcavatorView, ...]:
    return tuple(e for e in context.excavators if e.operational and e.planned_tph > MIN_PLANNED_TPH)


def load_share_minutes(view: ExcavatorView, payload_t: float) -> float:
    return 60.0 * payload_t / view.planned_tph


def score(view: ExcavatorView, request: TruckRequest, context: DispatchContext, slot: int = 0) -> Candidate:
    gap = 60.0 * (view.expected_t - view.committed_t) / view.planned_tph
    behind = max(-MAX_BEHIND_MIN, min(MAX_BEHIND_MIN, gap)) - slot * load_share_minutes(view, context.payload_t)
    travel = request.travel_minutes[view.id]
    free_at = view.free_at_min + slot * view.load_minutes
    queue = max(0.0, free_at - (context.now_min + travel))
    net = max(behind, 0.0) - context.travel_weight * travel - context.queue_weight * queue
    return Candidate(view.id, behind, travel, queue, net, view.planned_tph)


def gap_text(behind_min: float) -> str:
    if behind_min > 0:
        return messages.GAP_BEHIND.format(minutes=behind_min)
    return messages.GAP_AHEAD.format(minutes=-behind_min)


def _rank(candidates: Sequence[Candidate]) -> list[Candidate]:
    return sorted(candidates, key=lambda c: (-c.score, c.travel_min))


def _reason(chosen: Candidate, ranked: Sequence[Candidate], batch: int) -> tuple[str, str | None]:
    template = messages.ASSIGN_REASON if chosen.behind_min > 0 else messages.ASSIGN_REASON_ON_PLAN
    text = template.format(
        target=chosen.target,
        behind=chosen.behind_min,
        ahead=-chosen.behind_min,
        rate=chosen.rate_tph,
        travel=chosen.travel_min,
        queue=chosen.queue_min,
        count=len(ranked),
    )
    others = [c for c in ranked if c.target != chosen.target]
    runner_up = others[0] if others else None
    if runner_up is not None:
        text += messages.ASSIGN_RUNNER_UP.format(
            target=runner_up.target, gap=gap_text(runner_up.behind_min), travel=runner_up.travel_min
        )
    if batch > 1:
        text += messages.ASSIGN_JOINT.format(batch=batch)
    return text, runner_up.target if runner_up else None


def wait_decision(request: TruckRequest) -> Decision:
    reason = messages.ASSIGN_NONE.format(node=request.node)
    return Decision(request.truck_id, DecisionKind.WAIT, None, DecisionMethod.GREEDY, reason)


def assign_one(request: TruckRequest, context: DispatchContext) -> Decision:
    views = eligible(context)
    if not views:
        return wait_decision(request)
    ranked = _rank([score(v, request, context) for v in views])
    reason, runner_up = _reason(ranked[0], ranked, 1)
    return Decision(
        request.truck_id, DecisionKind.ASSIGN, ranked[0].target, DecisionMethod.GREEDY, reason, tuple(ranked), runner_up
    )


def assign_jointly(requests: Sequence[TruckRequest], context: DispatchContext) -> list[Decision]:
    if len(requests) == 1:
        return [assign_one(requests[0], context)]
    views = eligible(context)
    if not views:
        return [wait_decision(request) for request in requests]
    slots = [(view, k) for view in views for k in range(len(requests))]
    cells = [[score(view, request, context, k) for view, k in slots] for request in requests]
    rows, cols = linear_sum_assignment(np.array([[-cell.score for cell in row] for row in cells]))
    decisions: list[Decision] = []
    for row, col in zip(rows, cols, strict=True):
        request, chosen = requests[row], cells[row][col]
        alone = _rank([score(v, request, context) for v in views])
        reason, runner_up = _reason(chosen, alone, len(requests))
        others = tuple(c for c in alone if c.target != chosen.target)
        decisions.append(
            Decision(
                request.truck_id,
                DecisionKind.ASSIGN,
                chosen.target,
                DecisionMethod.HUNGARIAN,
                reason,
                (chosen, *others),
                runner_up,
                len(requests),
            )
        )
    return decisions
