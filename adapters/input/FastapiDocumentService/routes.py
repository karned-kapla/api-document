from fastapi import APIRouter, status

from .dtos import (
    ErrorResponse,
    DocumentCreateRequest,
    DocumentResponse,
    DocumentsListResponse,
)
from .handlers import DocumentRequestHandler


def create_health_router(version: str) -> APIRouter:
    """
    Create the health check router.

    Args:
        version: API version

    Returns:
        Configured APIRouter for health endpoints
    """
    router = APIRouter(prefix = "/document/v1", tags = ["Health"])

    @router.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "service": "Document Document API",
            "architecture": "hexagonal-with-input-port",
            "version": version
        }

    return router


def create_document_router(handler: DocumentRequestHandler) -> APIRouter:
    """
    Create the document management router.

    Args:
        handler: Request handler for document operations

    Returns:
        Configured APIRouter for document endpoints
    """
    router = APIRouter(prefix = "/document/v1", tags = ["Documents"])

    @router.post(
        "/",
        response_model = DocumentResponse,
        status_code = status.HTTP_201_CREATED,
        summary = "Create a new document",
        responses = {
            201: {
                "description": "Document created successfully",
                "model": DocumentResponse
            },
            400: {
                "description": "Invalid request",
                "model": ErrorResponse
            },
            500: {
                "description": "Internal server error",
                "model": ErrorResponse
            }
        }
    )
    async def create_document(request: DocumentCreateRequest) -> DocumentResponse:
        """
        Create a new document or return existing one if it already exists.

        - **name**: Name of the document (required, 1-200 characters)

        Returns the created or existing document with its UUID.
        """
        return handler.handle_create_document(request)

    @router.get(
        "/{name}",
        response_model = DocumentResponse,
        summary = "Get an document by name",
        responses = {
            200: {
                "description": "Document found",
                "model": DocumentResponse
            },
            404: {
                "description": "Document not found",
                "model": ErrorResponse
            }
        }
    )
    async def get_document_by_name(name: str) -> DocumentResponse:
        """
        Retrieve an document by its name.

        - **name**: Name of the document to search for
        """
        return handler.handle_get_document(name)

    @router.get(
        "/",
        response_model = DocumentsListResponse,
        summary = "List all documents",
        responses = {
            200: {
                "description": "List of all documents",
                "model": DocumentsListResponse
            }
        }
    )
    async def list_documents() -> DocumentsListResponse:
        """
        Retrieve all documents.

        Returns a standardized response with the list of all documents and count.
        """
        return handler.handle_list_documents()

    return router
