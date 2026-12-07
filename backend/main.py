"""
FastAPI Application — VeriCite Backend.

Entry point for the Neuro-Symbolic Citation Verification API.
Supports hot-reload via uvicorn --reload for Docker dev.
"""

import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

if "pytest" not in sys.modules:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent / ".env", override=False)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from backend.app.api.v1.router import api_router
from backend.app.core.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup/shutdown events."""
    import asyncio
    import logging

    _log = logging.getLogger("vericite.startup")
    settings = get_settings()

    if (
        not settings.DEBUG
        and settings.JWT_SECRET_KEY == "vericite-super-secret-jwt-key-for-academic-integrity-2026"
    ):
        _log.warning(
            "Using default development JWT_SECRET_KEY while DEBUG=False. "
            "Set a strong random JWT_SECRET_KEY before production deployment."
        )

    # Áp dụng System Settings do admin đã lưu và khôi phục lịch sử background jobs
    try:
        from backend.app.api.deps import get_document_store
        from backend.app.services.job_manager import get_job_manager
        from backend.app.services.runtime_config import apply_runtime_settings

        apply_runtime_settings(get_document_store().get_system_settings())
        get_job_manager().restore_from_store()
    except Exception as exc:
        _log.warning("Startup runtime-config/job restore failed: %s", exc)

    if getattr(settings, "PREWARM_MODELS", True):
        # Pre-warm ML models in background thread to avoid blocking event loop
        loop = asyncio.get_event_loop()

        def _prewarm_models():
            try:
                _log.info("Pre-warming TextEmbedder ...")
                from backend.app.modules.neuro_checker.embedder import TextEmbedder
                embedder = TextEmbedder()
                embedder._load_model()
                if getattr(settings, "MULTILINGUAL_AUTO_ROUTING", True):
                    embedder._load_multilingual_model()
                _log.info("TextEmbedder ready.")
            except Exception as exc:
                _log.warning("TextEmbedder pre-warm failed: %s", exc)

            try:
                if settings.NLI_ENABLED:
                    _log.info("Pre-warming NLIChecker ...")
                    from backend.app.modules.neuro_checker.nli_checker import NLIChecker
                    nli = NLIChecker()
                    nli._load_model()
                    if getattr(settings, "MULTILINGUAL_NLI_ENABLED", False):
                        nli._load_multilingual_model()
                    _log.info("NLIChecker ready.")
            except Exception as exc:
                _log.warning("NLIChecker pre-warm failed: %s", exc)

        await loop.run_in_executor(None, _prewarm_models)
    else:
        _log.info("Pre-warming skipped (PREWARM_MODELS=False).")

    yield
    # Shutdown: cleanup (nothing to do for now)


def create_app(lifespan_override=None) -> FastAPI:
    """Factory function to create the FastAPI application."""
    app = FastAPI(
        title="VeriCite API",
        description=(
            "Neuro-Symbolic Citation Integrity & Source Hallucination Checker. "
            "Upload student essays (PDF) and verify academic citation integrity "
            "across CrossRef, Semantic Scholar, and OpenAlex databases."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan_override or lifespan,
    )

    # CORS — allow frontend dev server, Docker frontend, Vercel deployments, and CORS_ORIGINS
    origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://frontend:5173",
        "http://localhost:3000",
    ]
    extra_origins = os.getenv("CORS_ORIGINS", "")
    if extra_origins:
        origins.extend(
            [o.strip().rstrip("/") for o in extra_origins.split(",") if o.strip()]
        )
    origin_regex = os.getenv("CORS_ALLOW_ORIGIN_REGEX", r"https://.*\.vercel\.app") or None

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_origin_regex=origin_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    # Compress large JSON payloads (admin lists, reports); SSE streams are excluded by Starlette.
    app.add_middleware(GZipMiddleware, minimum_size=1024)

    # Mount API v1 router
    app.include_router(api_router, prefix="/api/v1")

    # Health check
    @app.get("/health", tags=["System"])
    async def health_check():
        return {
            "status": "healthy",
            "service": "VeriCite API",
            "version": "1.0.0",
        }

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=["backend"],
    )
