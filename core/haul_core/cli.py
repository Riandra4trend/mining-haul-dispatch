"""Command line: solve the demo plan or compare dispatch policies, writing JSON and logging a summary."""

from __future__ import annotations

import argparse
import json
import logging
from collections.abc import Sequence
from pathlib import Path

from .logs import configure_logging
from .network.graph import RoadNetwork
from .plan.inputs import plan_input
from .plan.lp import solve_plan
from .scenario.demo_pit import demo_scenario
from .sim.config import ABLATION_POLICIES, COMPARED_POLICIES, Policy
from .sim.kpis import Kpi
from .sim.replications import run_comparison
from .sim.serialize import comparison_dict, plan_dict

SERVICE = "haul-sim"
log = logging.getLogger("haul.cli")


def _write(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _plan(args: argparse.Namespace) -> None:
    scenario = demo_scenario()
    network = RoadNetwork(scenario.nodes, scenario.roads)
    plan = solve_plan(plan_input(scenario, network, args.trucks or scenario.fleet.count))
    _write(Path(args.out), plan_dict(plan))
    log.info("plan solved", extra={"total_tph": plan.total_tph, "truck_bound": plan.truck_bound(), "out": args.out})


def _compare(args: argparse.Namespace) -> None:
    scenario = demo_scenario()
    policies, baseline = (ABLATION_POLICIES, Policy.DYNAMIC) if args.ablation else (COMPARED_POLICIES, Policy.FIXED)
    comparison = run_comparison(
        scenario,
        replications=args.replications,
        seed=args.seed,
        shift_hours=args.hours,
        trucks=args.trucks,
        policies=policies,
        baseline=baseline,
        progress=lambda done, total: log.debug("replication finished", extra={"done": done, "total": total}),
    )
    _write(Path(args.out), comparison_dict(comparison))
    for summary in comparison.summaries:
        tph = summary.kpis[Kpi.TONNES_PER_HOUR]
        log.info(
            "policy summary",
            extra={
                "policy": summary.policy.value,
                "tph_mean": round(tph.mean, 1),
                "tph_low": round(tph.low, 1),
                "tph_high": round(tph.high, 1),
            },
        )
    log.info("comparison written", extra={"out": args.out, "elapsed_s": comparison.elapsed_s})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=SERVICE, description="Mining Haul Dispatch simulation tools (synthetic data)")
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan", help="solve the upper-stage plan for the demo pit")
    plan.add_argument("--trucks", type=int, default=None)
    plan.add_argument("--out", default="data/plan.json")
    plan.set_defaults(handler=_plan)
    compare = commands.add_parser("compare", help="compare dispatch policies over replicated shifts")
    compare.add_argument("--replications", type=int, default=10)
    compare.add_argument("--seed", type=int, default=2026)
    compare.add_argument("--trucks", type=int, default=None)
    compare.add_argument("--hours", type=float, default=None)
    compare.add_argument("--out", default="data/comparison.json")
    compare.add_argument(
        "--ablation",
        action="store_true",
        help="compare dynamic dispatch with fuel scheduling and ramp control switched on one at a time",
    )
    compare.set_defaults(handler=_compare)
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    configure_logging(SERVICE)
    args = build_parser().parse_args(argv)
    args.handler(args)
