"""FastAPI application factory and entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import __version__
from .config import get_settings
from .database import init_db
from .routers import catalog, health, pantry, planning


@asynccontextmanager
async def lifespan(app: FastAPI):  # noqa: ARG001
    # Ensure schema exists on startup. In production this is replaced by
    # managed migrations (see docs/ROADMAP.md); create_all is fine for the MVP.
    init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        summary="Anticipate low groceries, find the best city-wide deals, "
        "and compile a weekly list with the fewest stops.",
        lifespan=lifespan,
    )

    app.include_router(health.router)
    app.include_router(catalog.router)
    app.include_router(pantry.router)
    app.include_router(planning.router)

    @app.get("/", tags=["system"])
    def root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "version": __version__,
            "docs": "/docs",
        }

    return app


app = create_app()
