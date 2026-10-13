"""Simulation settings and the dispatch policies it compares.

The comparison runs three policies: fixed assignment, dynamic dispatch, and dynamic dispatch with
fuel scheduling and ramp control. Two more switch on one of those mechanisms each, so an ablation can
show what fuel scheduling and ramp control contribute on their own.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from ..fuel.policy import FuelMode


class Policy(StrEnum):
    FIXED = "fixed"
    DYNAMIC = "dynamic"
    DYNAMIC_FUEL_RAMP = "dynamic_fuel_ramp"
    DYNAMIC_FUEL = "dynamic_fuel"
    DYNAMIC_RAMP = "dynamic_ramp"


@dataclass(frozen=True)
class PolicyTraits:
    dynamic: bool
    fuel_mode: FuelMode
    ramp_control: bool


POLICY_TRAITS: dict[Policy, PolicyTraits] = {
    Policy.FIXED: PolicyTraits(dynamic=False, fuel_mode=FuelMode.SHIFT_CHANGE, ramp_control=False),
    Policy.DYNAMIC: PolicyTraits(dynamic=True, fuel_mode=FuelMode.SHIFT_CHANGE, ramp_control=False),
    Policy.DYNAMIC_FUEL_RAMP: PolicyTraits(dynamic=True, fuel_mode=FuelMode.SCHEDULED, ramp_control=True),
    Policy.DYNAMIC_FUEL: PolicyTraits(dynamic=True, fuel_mode=FuelMode.SCHEDULED, ramp_control=False),
    Policy.DYNAMIC_RAMP: PolicyTraits(dynamic=True, fuel_mode=FuelMode.SHIFT_CHANGE, ramp_control=True),
}

COMPARED_POLICIES: tuple[Policy, ...] = (Policy.FIXED, Policy.DYNAMIC, Policy.DYNAMIC_FUEL_RAMP)
ABLATION_POLICIES: tuple[Policy, ...] = (
    Policy.DYNAMIC,
    Policy.DYNAMIC_FUEL,
    Policy.DYNAMIC_RAMP,
    Policy.DYNAMIC_FUEL_RAMP,
)


@dataclass(frozen=True)
class SimConfig:
    policy: Policy = Policy.DYNAMIC_FUEL_RAMP
    seed: int = 2026
    replication: int = 0
    shift_hours: float | None = None
    trucks: int | None = None
    breakdowns: bool = True
    release_waves: int = 3
    wave_gap_min: float = 4.0

    @property
    def traits(self) -> PolicyTraits:
        return POLICY_TRAITS[self.policy]
