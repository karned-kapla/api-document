"""
FastAPI adapter for the Document microservice.

This is a primary adapter that exposes the document use cases
through a REST API using FastAPI.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.ports.output.logger import Logger

from .handlers import DocumentRequestHandler
from .routes import create_health_router, create_document_router


class FastapiDocumentAdapter:
    """
    FastAPI adapter for document management.

    This adapter orchestrates the FastAPI application lifecycle
    and coordinates the routing and dependency injection.
    """

    VERSION = "2.0.0"
    TITLE = "Document Document API"
    DESCRIPTION = "Microservice de gestion des ingrédients pour Document (Architecture Hexagonale)"

    def __init__(self, handler: DocumentRequestHandler, logger: Logger):
        """Initialize the FastAPI adapter."""
        self.handler = handler
        self.logger = logger
        self.app = self._create_app()

    def _create_app(self) -> FastAPI:
        """
        Create and configure the FastAPI application.

        Returns:
            Configured FastAPI application instance
        """
        app = FastAPI(
            title = self.TITLE,
            description = self.DESCRIPTION,
            version = self.VERSION,
            lifespan = self._lifespan
        )

        return app

    @asynccontextmanager
    async def _lifespan(self, app: FastAPI):
        """
        Manage application startup and shutdown.

        Args:
            app: FastAPI application instance
        """
        # Register routers
        app.include_router(create_health_router(self.VERSION))
        app.include_router(create_document_router(self.handler))

        self.logger.info(f"🚀 API FastAPI démarrée - {self.TITLE} v{self.VERSION}")

        yield

        # Shutdown
        self.logger.info("🛑 Arrêt de l'API FastAPI")

    def get_app(self) -> FastAPI:
        """
        Get the FastAPI application instance.

        Returns:
            FastAPI application
        """
        return self.app
