"""Health and the static description of the pit: nodes, roads, areas and equipment."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request
from haul_core.version import app_version

from .. import messages
from ..services import Services
from .deps import services

router = APIRouter()
MAP_MARGIN_M = 120.0


@router.get("/health")
async def health(request: Request) -> dict[str, Any]:
    built: Services | None = request.app.state.services
    return {
        "status": messages.HEALTH_OK if built is not None else messages.HEALTH_STARTING,
        "service": request.app.title,
        "version": app_version(),
        "comparison": built.comparison.status.value if built is not None else None,
    }


@router.get("/api/network")
async def network(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    scenario, graph = deps.scenario, deps.network
    xs = [n.x for n in graph.nodes] + [p[0] for a in scenario.areas for p in a.points]
    ys = [n.y for n in graph.nodes] + [p[1] for a in scenario.areas for p in a.points]
    return {
        "site": scenario.site,
        "name": scenario.name,
        "synthetic": True,
        "shift": {
            "start_minute": scenario.shift_start_minute,
            "hours": scenario.shift_hours,
            "timezone": scenario.timezone_label,
        },
        "bounds": {
            "min_x": min(xs) - MAP_MARGIN_M,
            "min_y": min(ys) - MAP_MARGIN_M,
            "max_x": max(xs) + MAP_MARGIN_M,
            "max_y": max(ys) + MAP_MARGIN_M,
        },
        "nodes": [node.model_dump(mode="json") for node in graph.nodes],
        "roads": [
            {
                "id": road.id,
                "name": road.name,
                "a": road.a,
                "b": road.b,
                "single_lane": road.single_lane,
                "points": [list(p) for p in graph.arc(road.a, road.b).points],
                "length_m": round(graph.arc(road.a, road.b).length_m, 1),
                "grade_pct": round(graph.arc(road.a, road.b).grade_pct, 2),
            }
            for road in graph.roads
        ],
        "areas": [area.model_dump(mode="json") for area in scenario.areas],
        "excavators": [spec.model_dump(mode="json") for spec in scenario.excavators],
        "destinations": [spec.model_dump(mode="json") for spec in scenario.destinations],
        "fuel_bay": scenario.fuel_bay.model_dump(mode="json"),
        "fleet": scenario.fleet.model_dump(mode="json"),
        "quality_band": scenario.quality_band.model_dump(mode="json"),
    }
