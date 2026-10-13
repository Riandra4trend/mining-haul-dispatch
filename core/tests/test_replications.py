from __future__ import annotations

import pytest
from haul_core.scenario.demo_pit import demo_scenario
from haul_core.sim.config import ABLATION_POLICIES, COMPARED_POLICIES, Policy
from haul_core.sim.kpis import Kpi
from haul_core.sim.replications import confidence_interval, run_comparison
from haul_core.sim.serialize import comparison_dict


def test_t_interval_matches_a_hand_computation():
    interval = confidence_interval([1.0, 2.0, 3.0, 4.0, 5.0])
    assert interval.mean == pytest.approx(3.0)
    assert interval.sd == pytest.approx(1.5811388)
    assert interval.low == pytest.approx(3.0 - 2.7764451 * 1.5811388 / 5**0.5)
    assert interval.high == pytest.approx(3.0 + 2.7764451 * 1.5811388 / 5**0.5)


def test_a_single_value_has_a_degenerate_interval():
    interval = confidence_interval([4.2])
    assert (interval.low, interval.high, interval.n) == (4.2, 4.2, 1)


def test_comparison_pairs_each_policy_with_the_baseline():
    seen: list[tuple[int, int]] = []
    result = run_comparison(
        demo_scenario(), replications=2, shift_hours=1.5, progress=lambda done, total: seen.append((done, total))
    )
    assert seen[-1] == (6, 6)
    assert [s.policy for s in result.summaries] == list(COMPARED_POLICIES)
    assert len(result.differences) == 2 * len(Kpi)
    difference = next(d for d in result.differences if d.policy == Policy.DYNAMIC and d.kpi == Kpi.TONNES_PER_HOUR)
    paired = [
        a[Kpi.TONNES_PER_HOUR] - b[Kpi.TONNES_PER_HOUR]
        for a, b in zip(result.runs[Policy.DYNAMIC], result.runs[Policy.FIXED], strict=True)
    ]
    assert difference.interval.mean == pytest.approx(sum(paired) / 2)
    assert difference.conclusive == (not difference.interval.spans_zero())


def test_an_ablation_measures_each_mechanism_against_dynamic_dispatch():
    result = run_comparison(
        demo_scenario(), replications=2, shift_hours=1.0, policies=ABLATION_POLICIES, baseline=Policy.DYNAMIC
    )
    assert result.baseline == Policy.DYNAMIC
    assert {d.policy for d in result.differences} == {
        Policy.DYNAMIC_FUEL,
        Policy.DYNAMIC_RAMP,
        Policy.DYNAMIC_FUEL_RAMP,
    }
    published = comparison_dict(result)
    assert published["baseline"] == "dynamic"
    assert list(published["runs"]) == [policy.value for policy in ABLATION_POLICIES]
    assert all(len(runs) == 2 for runs in published["runs"].values())
    mean = published["policies"][0]["kpis"]["tonnes_per_hour"]["mean"]
    assert mean == pytest.approx(sum(run["tonnes_per_hour"] for run in published["runs"]["dynamic"]) / 2, abs=1e-3)
