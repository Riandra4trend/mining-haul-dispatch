"""Everything the routes need, built once at start-up: the pit, the replayed shift and the comparisons."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from haul_core.network.graph import RoadNetwork
from haul_core.scenario.demo_pit import demo_scenario
from haul_core.scenario.model import Scenario
from haul_core.sim.config import SimConfig
from haul_core.sim.engine import run_shift
from haul_core.sim.replications import run_comparison
from haul_core.sim.serialize import comparison_dict

from .comparison import ComparisonStore, Compute, read_json_file
from .live.replay import Clock, LiveReplay, ReplayClock
from .settings import Settings

log = logging.getLogger("haul.api.services")


@dataclass
class Services:
    settings: Settings
    scenario: Scenario
    network: RoadNetwork
    replay: LiveReplay
    comparison: ComparisonStore
    ablation: dict[str, Any] | None = None


def default_compute(settings: Settings, scenario: Scenario) -> Compute:
    def compute(progress: Callable[[int, int], None]) -> dict[str, Any]:
        comparison = run_comparison(
            scenario,
            replications=settings.comparison_replications,
            seed=settings.comparison_seed,
            shift_hours=settings.comparison_hours,
            progress=progress,
        )
        return comparison_dict(comparison)

    return compute


def build_services(settings: Settings, clock: Clock | None = None, compute: Compute | None = None) -> Services:
    scenario = demo_scenario()
    network = RoadNetwork(scenario.nodes, scenario.roads)
    result = run_shift(scenario, SimConfig(policy=settings.live_policy, seed=settings.live_seed), network)
    replay_clock = clock or ReplayClock(settings.replay_start_min, settings.replay_speed, result.shift_minutes)
    hours = settings.comparison_hours or scenario.shift_hours
    suffix = f"r{settings.comparison_replications}-s{settings.comparison_seed}-h{hours:g}.json"
    name = f"comparison-{suffix}"
    files = (settings.data_dir / name, settings.results_dir / name) if compute is None else (None, None)
    store = ComparisonStore(compute or default_compute(settings, scenario), *files)
    ablation = read_json_file(settings.results_dir / f"ablation-{suffix}")
    log.info(
        "live shift simulated",
        extra={
            "policy": settings.live_policy.value,
            "loads": len(result.trace.loads),
            "decisions": len(result.trace.decisions),
        },
    )
    return Services(settings, scenario, network, LiveReplay(result, replay_clock), store, ablation)
