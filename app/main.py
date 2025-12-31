"""FastAPI application factory and startup/shutdown."""
import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app

from app.api.dependencies import get_storage
from app.api.endpoints import router
from app.api.middleware import RequestIDMiddleware
from app.config import settings
from app.core.chain import create_genesis_block
from app.core.asr import ASRError
from app.services.audio import AudioValidationError


# Configure logging
def setup_logging():
    """Configure structured logging."""
    log_format = (
        '{"time": "%(asctime)s", "level": "%(levelname)s", "name": "%(name)s", "message": "%(message)s"}'
        if settings.log_format == "json"
        else "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format=log_format,
        stream=sys.stdout,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown tasks.
    """
    logger = logging.getLogger(__name__)

    # Startup
    logger.info("Starting application", extra={"version": settings.api_version})

    # Initialize chain with genesis block
    storage = get_storage()
    latest = await storage.get_latest_block()
    if latest is None:
        genesis = create_genesis_block()
        await storage.append_block(genesis)
        logger.info(
            "Genesis block created",
            extra={"block_hash": genesis.hash, "index": genesis.index},
        )

    logger.info("Application started")

    yield

    # Shutdown
    logger.info("Shutting down application")


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.

    Returns:
        Configured FastAPI app instance
    """
    setup_logging()
    logger = logging.getLogger(__name__)

    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        debug=settings.debug,
        lifespan=lifespan,
    )

    # Add middleware
    app.add_middleware(RequestIDMiddleware)

    # Include routers
    app.include_router(router)

    # Mount Prometheus metrics
    metrics_app = make_asgi_app()
    app.mount("/metrics", metrics_app)

    # Exception handlers
    @app.exception_handler(ASRError)
    async def asr_error_handler(request, exc):
        return JSONResponse(
            status_code=500,
            content={"error": "ASR Error", "detail": str(exc)},
        )

    @app.exception_handler(AudioValidationError)
    async def audio_error_handler(request, exc):
        return JSONResponse(
            status_code=400,
            content={"error": "Audio Validation Error", "detail": str(exc)},
        )

    logger.info("Application configured")

    return app


# Create app instance
app = create_app()

