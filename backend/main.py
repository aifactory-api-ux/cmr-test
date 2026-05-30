"""FastAPI main application for CMR test."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

from backend.db import init_db, seed_db
from backend.shared.config import init_config, get_config
from backend.shared.utils import now_utc
from backend.routers.opportunities import router as opportunities_router
from backend.routers.users import router as users_router
from backend.routers.ai_assistant import router as ai_router
from backend.routers.health import router as health_router
from backend.routers.export import router as export_router
from backend.routers.auth import router as auth_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown."""
    logger.info("Starting CMR test API...")

    try:
        config = init_config()
        logger.info(f"Configuration loaded. Version: {config.VERSION}")
    except ValueError as e:
        logger.error(f"Failed to initialize configuration: {e}")
        raise

    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized.")

    logger.info("Seeding database with initial data...")
    seed_db()
    logger.info("Database seeding complete.")

    yield

    logger.info("Shutting down CMR test API...")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    config = get_config()

    app = FastAPI(
        title="CMR test API",
        description="Mini CRM with AI Assistant for APIUX LABS commercial team",
        version=config.VERSION,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.ALLOWED_ORIGINS.split(","),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth_router)
    app.include_router(ai_router)
    app.include_router(opportunities_router)
    app.include_router(users_router)
    app.include_router(health_router)
    app.include_router(export_router)

    @app.get("/metrics", tags=["metrics"])
    async def metrics():
        """Prometheus metrics endpoint."""
        from prometheus_client import CONTENT_TYPE_LATEST
        from backend.db import SessionLocal

        db = SessionLocal()
        try:
            from backend.metrics import update_opportunity_metrics
            update_opportunity_metrics(db)
        finally:
            db.close()

        from backend.metrics import get_metrics
        return Response(content=get_metrics(), media_type=CONTENT_TYPE_LATEST)

    @app.get("/", tags=["root"])
    async def root():
        """Root endpoint."""
        return {
            "message": "CMR test API",
            "version": config.VERSION,
            "docs": "/docs",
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
    )
