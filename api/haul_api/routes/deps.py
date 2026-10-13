"""Route dependencies."""

from __future__ import annotations

from fastapi import Request

from ..errors import ServiceUnavailableError
from ..services import Services


def services(request: Request) -> Services:
    built: Services | None = request.app.state.services
    if built is None:
        raise ServiceUnavailableError()
    return built
