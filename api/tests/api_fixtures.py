"""Shared API test fixtures: one simulated shift, replayed at a fixed minute."""

from __future__ import annotations

from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from haul_api.live.replay import FixedClock
from haul_api.main import create_app
from haul_api.services import Services, build_services
from haul_api.settings import Settings
from haul_core.scenario.demo_pit import demo_scenario
from haul_core.sim.replications import run_comparison
from haul_core.sim.serialize import comparison_dict

REPLAY_MINUTE = 300.0


def quick_compute(progress: Callable[[int, int], None]) -> dict[str, Any]:
    return comparison_dict(run_comparison(demo_scenario(), replications=2, shift_hours=1.0, progress=progress))


@lru_cache(maxsize=1)
def shared_services() -> Services:
    settings = Settings(compute_comparison=False, web_dist=Path("does-not-exist"))
    return build_services(settings, clock=FixedClock(REPLAY_MINUTE), compute=quick_compute)


def make_app(web_dist: Path | None = None) -> FastAPI:
    settings = Settings(compute_comparison=False, web_dist=web_dist or Path("does-not-exist"))
    return create_app(settings, shared_services())
