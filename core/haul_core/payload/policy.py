"""The 10/10/20 payload policy and the payload histogram.

For a set of loads with one target payload: the mean must not exceed the target, no more than 10
percent of loads may be above 110 percent of target, and no load may be above 120 percent.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from .. import messages

OVER_110 = 1.10
OVER_120 = 1.20
MAX_SHARE_OVER_110 = 0.10


class PayloadBand(StrEnum):
    UNDER_90 = "under_90"
    FROM_90_TO_100 = "90_100"
    FROM_100_TO_110 = "100_110"
    FROM_110_TO_120 = "110_120"
    OVER_120 = "over_120"


@dataclass(frozen=True)
class HistogramBin:
    low_pct: float
    high_pct: float
    count: int
    band: PayloadBand


@dataclass(frozen=True)
class ComplianceReport:
    loads: int
    target_t: float
    mean_pct: float
    share_over_110_pct: float
    count_over_120: int
    mean_ok: bool
    over_110_ok: bool
    over_120_ok: bool
    bands: dict[PayloadBand, int]
    findings: tuple[str, ...]

    @property
    def compliant(self) -> bool:
        return self.mean_ok and self.over_110_ok and self.over_120_ok


def band_of(ratio: float) -> PayloadBand:
    if ratio > OVER_120:
        return PayloadBand.OVER_120
    if ratio > OVER_110:
        return PayloadBand.FROM_110_TO_120
    if ratio > 1.0:
        return PayloadBand.FROM_100_TO_110
    if ratio >= 0.9:
        return PayloadBand.FROM_90_TO_100
    return PayloadBand.UNDER_90


def evaluate(payloads_t: Sequence[float], target_t: float) -> ComplianceReport:
    ratios = [p / target_t for p in payloads_t]
    bands = dict.fromkeys(PayloadBand, 0)
    for ratio in ratios:
        bands[band_of(ratio)] += 1
    loads = len(ratios)
    mean = sum(ratios) / loads if loads else 0.0
    over_110 = sum(1 for r in ratios if r > OVER_110)
    over_120 = sum(1 for r in ratios if r > OVER_120)
    share = over_110 / loads if loads else 0.0
    mean_ok, over_110_ok, over_120_ok = mean <= 1.0 + 1e-12, share <= MAX_SHARE_OVER_110 + 1e-12, over_120 == 0
    findings = [
        text
        for ok, text in (
            (mean_ok, messages.PAYLOAD_MEAN_HIGH),
            (over_110_ok, messages.PAYLOAD_OVER_110),
            (over_120_ok, messages.PAYLOAD_OVER_120),
        )
        if not ok
    ]
    return ComplianceReport(
        loads=loads,
        target_t=target_t,
        mean_pct=round(100 * mean, 2),
        share_over_110_pct=round(100 * share, 2),
        count_over_120=over_120,
        mean_ok=mean_ok,
        over_110_ok=over_110_ok,
        over_120_ok=over_120_ok,
        bands=bands,
        findings=tuple(findings) or (messages.PAYLOAD_COMPLIANT,),
    )


def histogram(payloads_t: Sequence[float], target_t: float, width_pct: float = 2.5) -> tuple[HistogramBin, ...]:
    low_edge, high_edge = 70.0, 135.0
    edges = [low_edge + i * width_pct for i in range(int((high_edge - low_edge) / width_pct) + 1)]
    counts = [0] * (len(edges) - 1)
    for payload in payloads_t:
        pct = min(max(100 * payload / target_t, low_edge), high_edge - 1e-9)
        counts[int((pct - low_edge) // width_pct)] += 1
    return tuple(
        HistogramBin(edges[i], edges[i + 1], counts[i], band_of((edges[i] + width_pct / 2) / 100))
        for i in range(len(counts))
    )
