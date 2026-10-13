"""User-facing API copy, keyed by stable error codes. Never exception text, SQL or internal paths."""

from __future__ import annotations

INTERNAL_ERROR = "internal_error"
NOT_FOUND = "not_found"
VALIDATION_ERROR = "validation_error"
SERVICE_UNAVAILABLE = "service_unavailable"
DECISION_NOT_FOUND = "decision_not_found"
UNKNOWN_EXCAVATOR = "unknown_excavator"
PLAN_FAILED = "plan_failed"
BAD_REQUEST = "bad_request"

ERROR_MESSAGES: dict[str, str] = {
    INTERNAL_ERROR: (
        "The server could not complete the request. Try again, and quote the request id if it keeps failing."
    ),
    NOT_FOUND: "Nothing exists at this address.",
    VALIDATION_ERROR: "Some fields are invalid.",
    SERVICE_UNAVAILABLE: "The service is still starting. Try again in a few seconds.",
    DECISION_NOT_FOUND: "No dispatch decision with this id has been made yet.",
    UNKNOWN_EXCAVATOR: "This excavator does not exist in the pit.",
    PLAN_FAILED: "The haulage plan could not be solved for these inputs.",
    BAD_REQUEST: "The request is invalid.",
    "invalid_network": "The road network definition is invalid.",
    "unknown_node": "This place does not exist in the road network.",
    "no_route": "No road connects these places.",
    "ramp_safety_violation": "A ramp booking conflict was refused.",
    "invalid_scenario": "The scenario is invalid.",
    "invalid_sensor_message": "The sensor message could not be read.",
}

HEALTH_OK = "ok"
HEALTH_STARTING = "starting"


def error_message(code: str) -> str:
    return ERROR_MESSAGES.get(code, ERROR_MESSAGES[BAD_REQUEST])
