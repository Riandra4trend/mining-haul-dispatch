"""The one place an exception becomes a response: ``{"error": {"code", "message", "details", "request_id"}}``."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from haul_core.errors import HaulError, NoRouteError, PlanSolveError, ScenarioError, UnknownNodeError
from haul_core.logs import REQUEST_ID
from haul_core.sensors.adapters import SensorMessageError
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import messages

log = logging.getLogger("haul.api.errors")

DOMAIN_STATUS: dict[type[HaulError], int] = {
    UnknownNodeError: 404,
    NoRouteError: 404,
    ScenarioError: 422,
    SensorMessageError: 422,
    PlanSolveError: 503,
}


class AppError(Exception):
    status_code = 400
    code = messages.BAD_REQUEST

    def __init__(self, details: Any = None) -> None:
        super().__init__(self.code)
        self.details = details


class NotFoundError(AppError):
    status_code = 404
    code = messages.NOT_FOUND


class DecisionNotFoundError(NotFoundError):
    code = messages.DECISION_NOT_FOUND


class UnknownExcavatorError(AppError):
    status_code = 422
    code = messages.UNKNOWN_EXCAVATOR


class ServiceUnavailableError(AppError):
    status_code = 503
    code = messages.SERVICE_UNAVAILABLE


def envelope(status: int, code: str, details: Any = None) -> JSONResponse:
    body = {
        "error": {
            "code": code,
            "message": messages.error_message(code),
            "details": details,
            "request_id": REQUEST_ID.get(),
        }
    }
    return JSONResponse(status_code=status, content=body)


async def _app_error(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, AppError)
    return envelope(error.status_code, error.code, error.details)


async def _domain_error(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, HaulError)
    status = next((s for kind, s in DOMAIN_STATUS.items() if isinstance(error, kind)), 500)
    log.warning("domain error", extra={"code": error.code, "status": status})
    return envelope(
        status, error.code if status != 500 else messages.INTERNAL_ERROR, error.details if status < 500 else None
    )


async def _validation_error(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, RequestValidationError)
    details = [
        {"loc": [str(part) for part in item.get("loc", ())], "msg": item.get("msg", "")} for item in error.errors()
    ]
    return envelope(422, messages.VALIDATION_ERROR, details)


async def _http_error(_: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, StarletteHTTPException)
    code = messages.NOT_FOUND if error.status_code == 404 else messages.BAD_REQUEST
    return envelope(error.status_code, code)


def install_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)
    app.add_exception_handler(HaulError, _domain_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(StarletteHTTPException, _http_error)
