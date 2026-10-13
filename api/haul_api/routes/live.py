"""Live state, decisions with reasons, KPIs, payload compliance, site feeds and the policy comparison."""

from __future__ import annotations

import asyncio
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect
from haul_core.dispatch.model import DecisionKind

from ..errors import DecisionNotFoundError
from ..live.reports import kpi_series, payload_report
from ..live.sensors import sensor_report
from ..live.snapshot import decision_detail, decision_summary, live_state
from ..services import Services
from .deps import services

router = APIRouter()
FRAME_TYPE = "frame"


@router.get("/api/live/state")
async def state(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    return live_state(deps.replay, deps.replay.now())


@router.get("/api/decisions")
async def decisions(
    deps: Annotated[Services, Depends(services)],
    limit: Annotated[int, Query(ge=1, le=500)] = 60,
    kind: DecisionKind | None = None,
    truck_id: Annotated[str | None, Query(max_length=16)] = None,
    target: Annotated[str | None, Query(max_length=16)] = None,
) -> dict[str, Any]:
    minute = deps.replay.now()
    records = [
        r
        for r in deps.replay.decisions_until(minute)
        if (kind is None or r.decision.kind == kind)
        and (truck_id is None or r.decision.truck_id == truck_id)
        and (target is None or r.decision.target == target)
    ]
    return {
        "time_min": round(minute, 3),
        "total": len(records),
        "items": [decision_summary(r) for r in reversed(records[-limit:])],
    }


@router.get("/api/decisions/{decision_id}")
async def decision(decision_id: int, deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    record = deps.replay.decision(decision_id, deps.replay.now())
    if record is None:
        raise DecisionNotFoundError({"decision_id": decision_id})
    return decision_detail(record)


@router.get("/api/kpis")
async def kpis(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    minute = deps.replay.now()
    return {
        "time_min": round(minute, 3),
        "synthetic": True,
        "kpis": deps.replay.kpis_at(minute).as_dict(),
        "series": kpi_series(deps.replay, minute),
    }


@router.get("/api/payload")
async def payload(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    return payload_report(deps.replay, deps.replay.now())


@router.get("/api/sensors")
def sensors(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    return sensor_report(deps.replay, deps.replay.now())


@router.get("/api/comparison")
async def comparison(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    return deps.comparison.view()


@router.get("/api/comparison/ablation")
async def ablation(deps: Annotated[Services, Depends(services)]) -> dict[str, Any]:
    return {"available": deps.ablation is not None, "result": deps.ablation}


@router.websocket("/ws/live")
async def live_socket(websocket: WebSocket) -> None:
    built: Services | None = websocket.app.state.services
    await websocket.accept()
    if built is None:
        await websocket.close(code=1013)
        return
    try:
        while True:
            await websocket.send_json({"type": FRAME_TYPE, **live_state(built.replay, built.replay.now())})
            await asyncio.sleep(built.settings.frame_interval_s)
    except WebSocketDisconnect:
        return
