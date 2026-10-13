"""The synthetic results published in docs/results follow from the code and from their own runs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from haul_core.network.graph import RoadNetwork
from haul_core.scenario.demo_pit import demo_scenario
from haul_core.sim.config import COMPARED_POLICIES, SimConfig
from haul_core.sim.engine import run_shift
from haul_core.sim.kpis import Kpi
from haul_core.sim.replications import confidence_interval

RESULTS = Path(__file__).resolve().parents[2] / "docs" / "results"
PUBLISHED = (
    "comparison-r10-s2026-h12.json",
    "ablation-r10-s2026-h12.json",
    "fleet-t20-r10-s2026-h12.json",
    "fleet-t28-r10-s2026-h12.json",
)
ROUNDING = 2e-3


def load(name: str) -> dict[str, Any]:
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


def same_interval(published: dict[str, float], values: list[float]) -> bool:
    expected = confidence_interval(values)
    pairs = ((published["mean"], expected.mean), (published["low"], expected.low), (published["high"], expected.high))
    return published["n"] == expected.n and all(abs(a - b) <= ROUNDING for a, b in pairs)


@pytest.mark.parametrize("name", PUBLISHED)
def test_published_intervals_follow_from_the_published_runs(name):
    data = load(name)
    assert data["synthetic"] is True
    runs = data["runs"]
    for summary in data["policies"]:
        for kpi, interval in summary["kpis"].items():
            assert same_interval(interval, [run[kpi] for run in runs[summary["policy"]]])
    for difference in data["differences"]:
        kpi, policy, baseline = difference["kpi"], difference["policy"], difference["baseline"]
        paired = [a[kpi] - b[kpi] for a, b in zip(runs[policy], runs[baseline], strict=True)]
        assert same_interval(difference["interval"], paired)
        spans_zero = difference["interval"]["low"] <= 0 <= difference["interval"]["high"]
        assert difference["conclusive"] == (not spans_zero)


def test_the_first_published_replication_reproduces_from_the_code():
    data = load(PUBLISHED[0])
    scenario = demo_scenario()
    network = RoadNetwork(scenario.nodes, scenario.roads)
    for policy in COMPARED_POLICIES:
        config = SimConfig(policy=policy, seed=data["seed"], replication=0, shift_hours=data["shift_hours"])
        kpis = run_shift(scenario, config, network).kpis
        published = data["runs"][policy.value][0]
        assert {kpi.value: kpis.value(kpi) for kpi in Kpi} == pytest.approx(published, abs=1e-3)
