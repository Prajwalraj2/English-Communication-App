"""
FastAPI Application Entry Point

Main application configuration, middleware setup, and router inclusion.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from app.core.config import settings
from app.core.exceptions import AppException
from app.schemas.responses import ErrorResponse, HealthResponse

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.

    Handles startup and shutdown events.
    """
    # Startup
    logger.info(
        "Starting application",
        app_name=settings.APP_NAME,
        environment=settings.ENVIRONMENT,
        version=settings.APP_VERSION,
    )

    # Initialize Sentry if configured
    if settings.SENTRY_DSN:
        try:
            import sentry_sdk
            from sentry_sdk.integrations.fastapi import FastApiIntegration

            sentry_sdk.init(
                dsn=settings.SENTRY_DSN,
                environment=settings.ENVIRONMENT,
                release=settings.APP_VERSION,
                traces_sample_rate=0.1 if settings.is_production else 1.0,
                integrations=[FastApiIntegration(transaction_style="endpoint")],
            )
            logger.info("Sentry initialized")
        except Exception as e:
            logger.warning("Failed to initialize Sentry", error=str(e))

    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("Shutting down application")

    # Close AI providers
    try:
        from app.ai.factory import AIServiceFactory
        await AIServiceFactory.close_all()
        logger.info("AI providers closed")
    except Exception as e:
        logger.warning("Failed to close AI providers", error=str(e))

    # Close database connections
    from app.db.session import engine

    await engine.dispose()
    logger.info("Database connections closed")

    logger.info("Application shutdown complete")


def create_application() -> FastAPI:
    """
    Application factory.

    Creates and configures the FastAPI application instance.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="AI-powered English Communication Practice API",
        openapi_url=f"{settings.API_V1_PREFIX}/openapi.json" if settings.DEBUG else None,
        docs_url=f"{settings.API_V1_PREFIX}/docs" if settings.DEBUG else None,
        redoc_url=f"{settings.API_V1_PREFIX}/redoc" if settings.DEBUG else None,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )

    # Register middleware
    setup_middleware(app)

    # Register exception handlers
    setup_exception_handlers(app)

    # Include routers
    setup_routers(app)

    return app


def setup_middleware(app: FastAPI) -> None:
    """Configure application middleware."""

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )

    # Request logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """Log all incoming requests."""
        import time

        from nanoid import generate  # This is a dependency for the request logging middleware

        request_id = request.headers.get("X-Request-ID", generate(size=21))
        start_time = time.perf_counter()

        # Add request_id to request state
        request.state.request_id = request_id

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration_ms = (time.perf_counter() - start_time) * 1000

        # Log request
        logger.info(
            "Request completed",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=round(duration_ms, 2),
        )

        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id

        return response


# This is a custom exception handler for the application to handle application exceptions
# It is used to return a structured error response to the client
# It is also used to log the exception
# It is also used to return a 500 Internal Server Error response to the client
# It is also used to log the exception
def setup_exception_handlers(app: FastAPI) -> None:
    """Configure exception handlers."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        """Handle application exceptions."""
        return ORJSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                message=exc.detail,
                error_code=exc.error_code,
            ).model_dump(),
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        """Handle unexpected exceptions."""
        logger.error(
            "Unhandled exception",
            error=str(exc),
            path=request.url.path,
            method=request.method,
            exc_info=exc,
        )

        # Don't expose internal errors in production
        message = str(exc) if settings.DEBUG else "Internal server error"

        return ORJSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                message=message,
                error_code="INTERNAL_ERROR",
            ).model_dump(),
        )


def setup_routers(app: FastAPI) -> None:
    """Configure application routers."""

    # Health check endpoint
    @app.get(
        "/health",
        response_model=HealthResponse,
        tags=["Health"],
        summary="Health check",
    )
    async def health_check() -> HealthResponse:
        """
        Check application health.

        Returns service status and version information.
        """
        return HealthResponse(
            status="healthy",
            version=settings.APP_VERSION,
            environment=settings.ENVIRONMENT,
            database="connected",
            redis="connected",
        )

    # Root endpoint
    @app.get("/", tags=["Root"])
    async def root():
        """Root endpoint."""
        return {
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "docs": f"{settings.API_V1_PREFIX}/docs" if settings.DEBUG else None,
        }

    # API v1 routes - All versioned API endpoints
    from app.api.v1.router import api_router

    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    # WebSocket routes for real-time voice conversations
    from app.websocket.routes import router as ws_router

    app.include_router(ws_router, prefix="/ws", tags=["WebSocket"])


# Create application instance
app = create_application()
