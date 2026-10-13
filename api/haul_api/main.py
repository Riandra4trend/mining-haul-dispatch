"""Application factory. ``uvicorn haul_api.main:app`` serves the API and, when built, the web app."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from haul_core.logs import configure_logging
from haul_core.version import app_version

from .errors import NotFoundError, install_error_handlers
from .request_context import RequestContextMiddleware
from .routes import live, plan, site
from .services import Services, build_services
from .settings import Settings

TITLE = "haul-api"
API_PREFIXES = ("api/", "ws/", "health")


def mount_web(app: FastAPI, dist: Path) -> None:
    index = dist / "index.html"
    if not index.exists():
        return
    if (dist / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")
    root = dist.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str) -> FileResponse:
        if path.startswith(API_PREFIXES):
            raise NotFoundError()
        candidate = (dist / path).resolve()
        if path and candidate.is_file() and root in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(index)


def create_app(settings: Settings | None = None, services: Services | None = None) -> FastAPI:
    chosen = settings or Settings.from_env()
    configure_logging(chosen.service)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if app.state.services is None:
            app.state.services = build_services(chosen)
        if chosen.compute_comparison:
            app.state.services.comparison.start()
        yield

    app = FastAPI(title=TITLE, version=app_version(), lifespan=lifespan)
    app.state.services = services
    app.add_middleware(RequestContextMiddleware)
    install_error_handlers(app)
    app.include_router(site.router)
    app.include_router(plan.router)
    app.include_router(live.router)
    mount_web(app, chosen.web_dist)
    return app


app = create_app()
