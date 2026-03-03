"""
app/main.py
FastAPI application factory for Quotation AI.
"""
from __future__ import annotations

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.routes import analyze, export, health
from app.config import settings

log = structlog.get_logger()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Quotation AI",
        description=(
            "Intelligent Quote Line Extraction Agent. "
            "Upload a PDF, Excel, or Word quotation and get structured JSON back."
        ),
        version=settings.version,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # ── Rate limiting ─────────────────────────────────────────────────────────
    limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    # ── CORS ──────────────────────────────────────────────────────────────────
    origins = ["*"] if settings.app_env == "development" else []
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── API Routes ────────────────────────────────────────────────────────────
    app.include_router(health.router)
    app.include_router(analyze.router, prefix="/api/v1")
    app.include_router(export.router, prefix="/api/v1")

    # ── Static files (Web UI) ─────────────────────────────────────────────────
    import os
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    if os.path.isdir(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

        @app.get("/", include_in_schema=False)
        async def root() -> FileResponse:
            return FileResponse(os.path.join(static_dir, "index.html"))

    # ── Startup log ───────────────────────────────────────────────────────────
    @app.on_event("startup")
    async def on_startup() -> None:
        log.info(
            "quotation_ai.started",
            version=settings.version,
            env=settings.app_env,
            provider=settings.llm_provider,
            model=settings.resolved_model,
        )

    return app


app = create_app()
