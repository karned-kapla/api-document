"""FastAPI Document Service adapter."""

from .dtos import ErrorResponse, DocumentCreateRequest, DocumentResponse
from .fastapi_document_adapter import FastapiDocumentAdapter
from .handlers import DocumentRequestHandler
from .routes import create_health_router, create_document_router

__all__ = [
    # Main adapter
    "FastapiDocumentAdapter",
    # DTOs
    "DocumentCreateRequest",
    "DocumentResponse",
    "ErrorResponse",
    # Handlers
    "DocumentRequestHandler",
    # Routes
    "create_health_router",
    "create_document_router",
]
