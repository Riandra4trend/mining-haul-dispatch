"""The plan in force at the replay minute, and a what-if plan for a different fleet or outage."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from haul_core.plan.inputs import plan_input
from haul_core.plan.lp import solve_plan
from haul_core.plan.model import Plan
from haul_core.sim.serialize import plan_dict
from pydantic import BaseModel, Field

from ..errors import UnknownExcavatorError
from ..services import Services
from .deps import services

router = APIRouter(prefix="/api/plan")


class WhatIfRequest(BaseModel):
    trucks: int = Field(ge=1, le=60)
    excavators_down: list[str] = Field(default_factory=list, max_length=10)


def road_flows(plan: Plan, deps: Services) -> dict[str, float]:
    """Planned loaded tonnes per hour on every road, summed over the routes that use it."""

    flows: dict[str, float] = {}
    for route in plan.routes:
        src = deps.scenario.excavator(route.excavator_id).node
        dst = deps.scenario.destination(route.destination_id).node
        for arc in deps.network.route(src, dst, loaded=True).arcs:
            flows[arc.road_id] = flows.get(arc.road_id, 0.0) + route.tph
    return {road: round(tph, 1) for road, tph in flows.items()}


@router.get("")
async def current_plan(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    minute = deps.replay.now()
    record = deps.replay.plan_at(minute)
    return {
        "time_min": round(minute, 3),
        "since_min": record.start_min,
        "trigger": record.trigger,
        **plan_dict(record.plan),
        "road_flows": road_flows(record.plan, deps),
    }


@router.post("/what-if")
async def what_if(body: WhatIfRequest, deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    known = {spec.id for spec in deps.scenario.excavators}
    unknown = sorted(set(body.excavators_down) - known)
    if unknown:
        raise UnknownExcavatorError({"excavators_down": unknown})
    plan = solve_plan(plan_input(deps.scenario, deps.network, body.trucks, set(body.excavators_down)))
    return {
        "trucks": body.trucks,
        "excavators_down": body.excavators_down,
        **plan_dict(plan),
        "road_flows": road_flows(plan, deps),
    }
