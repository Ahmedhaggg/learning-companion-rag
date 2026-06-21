"""
FastAPI application entry point.

Configures the app factory, lifespan events (startup/shutdown),
registers routers and exception handlers.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import upload, chat, quiz
from app.core.exceptions import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Startup: initialize Qdrant collection, verify Postgres connection.
    Shutdown: cleanup resources.
    """
    # TODO: Initialize Qdrant collection
    # TODO: Verify Postgres connection
    yield
    # TODO: Cleanup resources


def create_app() -> FastAPI:
    """Application factory."""
    app = FastAPI(
        title="Learning Companion API",
        description="RAG-powered AI Learning Platform",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Register exception handlers
    register_exception_handlers(app)

    # Register routers
    app.include_router(upload.router, prefix="/api", tags=["Upload"])
    app.include_router(chat.router, prefix="/api", tags=["Chat"])
    app.include_router(quiz.router, prefix="/api", tags=["Quiz & Flashcards"])

    return app


app = create_app()


@app.get("/", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}
