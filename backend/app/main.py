"""MedCase AutoPub — FastAPI Application Factory."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import engine, Base
from app.routers import cases, consent, reports, review, publish, auth


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    # Startup: create tables (use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown: close connections
    await engine.dispose()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="MedCase AutoPub API",
        description="AI-powered medical case report pipeline: EMR → consent → publish",
        version="1.0.0",
        docs_url="/docs" if settings.app_env != "production" else None,
        redoc_url="/redoc" if settings.app_env != "production" else None,
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_hosts,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
    app.include_router(cases.router, prefix="/api/cases", tags=["Case Detection"])
    app.include_router(consent.router, prefix="/api/consent", tags=["Consent"])
    app.include_router(reports.router, prefix="/api/reports", tags=["Case Reports"])
    app.include_router(review.router, prefix="/api/review", tags=["Physician Review"])
    app.include_router(publish.router, prefix="/api/publish", tags=["Publication"])

    return app


app = create_app()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "medcase-autopub"}
