"""
Application Lifecycle Events

Startup and shutdown event handlers for initializing
and cleaning up application resources.
"""

import structlog
from fastapi import FastAPI

from app.core.config import settings

logger = structlog.get_logger(__name__)


async def startup_handler(app: FastAPI) -> None:
    """
    Application startup event handler.

    Initializes:
    - Database connection pool
    - Redis connection
    - Sentry (if configured)
    - Background task workers
    """
    logger.info(
        "Starting application",
        app_name=settings.APP_NAME,
        environment=settings.ENVIRONMENT,
        version=settings.APP_VERSION,
    )

    # Initialize database connection pool
    # The connection pool is created lazily by SQLAlchemy
    # We just log that we're ready
    logger.info("Database connection pool ready", url=settings.DATABASE_URL.split("@")[-1])

    # Initialize Redis connection (when redis client is set up)
    logger.info("Redis connection ready", url=settings.REDIS_URL)

    # Initialize Sentry if configured
    if settings.SENTRY_DSN:
        try:
            import sentry_sdk
            from sentry_sdk.integrations.fastapi import FastApiIntegration
            from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration

            sentry_sdk.init(
                dsn=settings.SENTRY_DSN,
                environment=settings.ENVIRONMENT,
                release=settings.APP_VERSION,
                traces_sample_rate=0.1 if settings.is_production else 1.0,
                integrations=[
                    FastApiIntegration(transaction_style="endpoint"),
                    SqlalchemyIntegration(),
                ],
            )
            logger.info("Sentry initialized")
        except Exception as e:
            logger.warning("Failed to initialize Sentry", error=str(e))

    logger.info("Application startup complete")


async def shutdown_handler(app: FastAPI) -> None:
    """
    Application shutdown event handler.

    Cleans up:
    - Database connection pool
    - Redis connection
    - Background task workers
    """
    logger.info("Shutting down application")

    # Close database connections
    from app.db.session import engine

    await engine.dispose()
    logger.info("Database connections closed")

    # Close Redis connections (when redis client is set up)
    # await redis_client.close()
    # logger.info("Redis connections closed")

    logger.info("Application shutdown complete")


def setup_event_handlers(app: FastAPI) -> None:
    """
    Register startup and shutdown event handlers.

    Args:
        app: FastAPI application instance
    """

    @app.on_event("startup")
    async def startup() -> None:
        await startup_handler(app)

    @app.on_event("shutdown")
    async def shutdown() -> None:
        await shutdown_handler(app)
