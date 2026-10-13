from __future__ import annotations

import json

from haul_core.cli import main


def test_plan_command_writes_the_plan(tmp_path):
    out = tmp_path / "plan.json"
    main(["plan", "--trucks", "22", "--out", str(out)])
    plan = json.loads(out.read_text(encoding="utf-8"))
    assert plan["truck_bound"] is True
    assert plan["routes"]


def test_compare_command_writes_labelled_synthetic_results(tmp_path):
    out = tmp_path / "comparison.json"
    main(["compare", "--replications", "2", "--hours", "1", "--out", str(out)])
    comparison = json.loads(out.read_text(encoding="utf-8"))
    assert comparison["synthetic"] is True
    assert "Synthetic" in comparison["note"]
    assert [p["policy"] for p in comparison["policies"]] == ["fixed", "dynamic", "dynamic_fuel_ramp"]
    assert comparison["baseline"] == "fixed"


def test_compare_ablation_measures_against_dynamic_dispatch(tmp_path):
    out = tmp_path / "ablation.json"
    main(["compare", "--ablation", "--replications", "2", "--hours", "1", "--out", str(out)])
    ablation = json.loads(out.read_text(encoding="utf-8"))
    assert ablation["baseline"] == "dynamic"
    assert list(ablation["runs"]) == ["dynamic", "dynamic_fuel", "dynamic_ramp", "dynamic_fuel_ramp"]
    assert {d["policy"] for d in ablation["differences"]} == {"dynamic_fuel", "dynamic_ramp", "dynamic_fuel_ramp"}
