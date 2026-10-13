"""Typed domain errors. Each carries a stable ``code`` that the API maps once to an HTTP response."""

from __future__ import annotations

from typing import Any


class HaulError(Exception):
    code = "haul_error"

    def __init__(self, message: str, details: Any = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class NetworkDefinitionError(HaulError):
    code = "invalid_network"


class UnknownNodeError(HaulError):
    code = "unknown_node"


class NoRouteError(HaulError):
    code = "no_route"


class PlanSolveError(HaulError):
    code = "plan_failed"


class SafetyViolationError(HaulError):
    """Two trucks travelling in opposite directions would occupy one single-lane segment."""

    code = "ramp_safety_violation"


class ScenarioError(HaulError):
    code = "invalid_scenario"
