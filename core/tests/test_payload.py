from __future__ import annotations

import pytest
from haul_core.payload.policy import PayloadBand, band_of, evaluate, histogram
from haul_core.payload.reconcile import PlanSegment, WeighedLoad, planned_tonnes, reconcile

TARGET = 100.0


def loads(*percent: float) -> list[float]:
    return [TARGET * p / 100 for p in percent]


def test_exactly_ten_percent_above_110_still_complies():
    report = evaluate(loads(*([95.0] * 9), 115.0), TARGET)
    assert report.share_over_110_pct == pytest.approx(10.0)
    assert report.over_110_ok
    assert report.compliant


def test_more_than_ten_percent_above_110_fails():
    report = evaluate(loads(*([92.0] * 8), 112.0, 113.0), TARGET)
    assert not report.over_110_ok
    assert not report.compliant
    assert any("110 percent" in text for text in report.findings)


def test_a_single_load_above_120_fails_the_policy():
    report = evaluate(loads(*([95.0] * 49), 121.0), TARGET)
    assert report.count_over_120 == 1
    assert not report.over_120_ok
    assert not report.compliant


def test_a_load_at_exactly_110_or_120_is_not_above_it():
    report = evaluate(loads(110.0, 120.0, 80.0, 85.0, 90.0, 95.0, 90.0, 80.0, 90.0, 90.0), TARGET)
    assert report.share_over_110_pct == pytest.approx(10.0)
    assert report.count_over_120 == 0


def test_mean_above_target_fails_even_without_outliers():
    report = evaluate(loads(101.0, 102.0, 103.0, 104.0), TARGET)
    assert not report.mean_ok
    assert not report.compliant


def test_bands_cover_every_load():
    report = evaluate(loads(85.0, 95.0, 105.0, 115.0, 125.0), TARGET)
    assert report.bands == {
        PayloadBand.UNDER_90: 1,
        PayloadBand.FROM_90_TO_100: 1,
        PayloadBand.FROM_100_TO_110: 1,
        PayloadBand.FROM_110_TO_120: 1,
        PayloadBand.OVER_120: 1,
    }
    assert band_of(1.0) == PayloadBand.FROM_90_TO_100


def test_histogram_counts_every_load_and_clamps_the_tails():
    bins = histogram(loads(50.0, 100.0, 101.0, 140.0), TARGET)
    assert sum(b.count for b in bins) == 4
    assert bins[0].count == 1
    assert bins[-1].count == 1


def test_planned_tonnes_follow_plan_changes_over_time():
    segments = [PlanSegment(0, 60, {"EX-01": 900}), PlanSegment(60, 720, {"EX-01": 600})]
    assert planned_tonnes(segments, until_min=120)["EX-01"] == pytest.approx(900 + 600)


def test_reconciliation_compares_weighed_with_plan_and_factor():
    segments = [PlanSegment(0, 120, {"EX-01": 900})]
    weighed = [WeighedLoad("EX-01", "ROM", 88.0, 10), WeighedLoad("EX-01", "ROM", 92.0, 20)]
    (row,) = reconcile(segments, weighed, nominal_payload_t=90.0, until_min=120, excavator_ids=["EX-01"])
    assert row.planned_t == pytest.approx(1800)
    assert row.weighed_t == pytest.approx(180)
    assert row.factor_t == pytest.approx(180)
    assert row.variance_vs_plan_pct == pytest.approx(-90.0)
    assert row.factor_vs_weighed_pct == pytest.approx(0.0)
