"""Compare dispatch policies over replicated shifts with common random numbers.

Every policy runs the same replications (same seed and replication index, so the same breakdowns,
payload draws and load times), and each KPI is reported as a mean with a 95 percent t-interval.
Policies are compared with the baseline on paired differences per replication; a difference whose
interval spans zero is reported as inconclusive. Every number is synthetic.
"""

from __future__ import annotations

import math
import statistics
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from scipy.stats import t as student_t

from ..network.graph import RoadNetwork
from ..scenario.model import Scenario
from .config import COMPARED_POLICIES, Policy, SimConfig
from .engine import run_shift
from .kpis import Kpi

CONFIDENCE = 0.95


@dataclass(frozen=True)
class Interval:
    mean: float
    low: float
    high: float
    sd: float
    n: int

    def spans_zero(self) -> bool:
        return self.low <= 0.0 <= self.high


@dataclass(frozen=True)
class PolicySummary:
    policy: Policy
    kpis: dict[Kpi, Interval]


@dataclass(frozen=True)
class PairedDifference:
    policy: Policy
    baseline: Policy
    kpi: Kpi
    interval: Interval

    @property
    def conclusive(self) -> bool:
        return not self.interval.spans_zero()


@dataclass(frozen=True)
class Comparison:
    replications: int
    shift_hours: float
    trucks: int
    seed: int
    summaries: tuple[PolicySummary, ...]
    differences: tuple[PairedDifference, ...]
    runs: dict[Policy, list[dict[Kpi, float]]] = field(default_factory=dict)
    elapsed_s: float = 0.0
    baseline: Policy = Policy.FIXED


def confidence_interval(values: Sequence[float], level: float = CONFIDENCE) -> Interval:
    n = len(values)
    mean = statistics.fmean(values) if n else 0.0
    if n < 2:
        return Interval(mean, mean, mean, 0.0, n)
    sd = statistics.stdev(values)
    half = float(student_t.ppf((1 + level) / 2, n - 1)) * sd / math.sqrt(n)
    return Interval(mean, mean - half, mean + half, sd, n)


def run_comparison(
    scenario: Scenario,
    replications: int,
    seed: int = 2026,
    shift_hours: float | None = None,
    trucks: int | None = None,
    policies: Sequence[Policy] = COMPARED_POLICIES,
    baseline: Policy = Policy.FIXED,
    progress: Callable[[int, int], None] | None = None,
) -> Comparison:
    started = time.perf_counter()
    network = RoadNetwork(scenario.nodes, scenario.roads)
    runs: dict[Policy, list[dict[Kpi, float]]] = {policy: [] for policy in policies}
    total, done = replications * len(policies), 0
    for replication in range(replications):
        for policy in policies:
            config = SimConfig(
                policy=policy, seed=seed, replication=replication, shift_hours=shift_hours, trucks=trucks
            )
            kpis = run_shift(scenario, config, network).kpis
            runs[policy].append({kpi: kpis.value(kpi) for kpi in Kpi})
            done += 1
            if progress is not None:
                progress(done, total)
    summaries = tuple(
        PolicySummary(policy, {kpi: confidence_interval([run[kpi] for run in runs[policy]]) for kpi in Kpi})
        for policy in policies
    )
    differences = tuple(
        PairedDifference(
            policy,
            baseline,
            kpi,
            confidence_interval([a[kpi] - b[kpi] for a, b in zip(runs[policy], runs[baseline], strict=True)]),
        )
        for policy in policies
        if policy != baseline and baseline in runs
        for kpi in Kpi
    )
    return Comparison(
        replications=replications,
        shift_hours=shift_hours or scenario.shift_hours,
        trucks=trucks or scenario.fleet.count,
        seed=seed,
        summaries=summaries,
        differences=differences,
        runs=runs,
        elapsed_s=round(time.perf_counter() - started, 2),
        baseline=baseline,
    )
