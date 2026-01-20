"""
Request handlers for the FastAPI adapter.

This module contains all business logic for handling HTTP requests.
"""

from datetime import UTC, datetime
from logging import Logger

from fastapi import HTTPException, status

from adapters.common.response_models import ErrorCode, ResponseMeta
from core.ports.input.document_service import DocumentService

from .dtos import (
    DocumentCreateRequest,
    DocumentData,
    DocumentResponse,
    DocumentsListData,
    DocumentsListResponse,
)


class DocumentRequestHandler:
    """
    Handler for document-related HTTP requests.

    This class contains the business logic for processing API requests
    and coordinating with the application core.
    """

    VERSION = "2.0.0"

    def __init__(self, document_service: DocumentService, logger: Logger):
        """
        Initialize the request handler.

        Args:
            container: Dependency injection container
        """
        self.logger = logger
        self.document_service = document_service

    def _create_meta(self) -> ResponseMeta:
        """Create response metadata."""
        return ResponseMeta(
            timestamp = datetime.now(UTC).isoformat(),
            version = self.VERSION
        )

    def handle_create_document(self, request: DocumentCreateRequest) -> DocumentResponse:
        """
        Handle document creation request.

        Args:
            request: Document creation request

        Returns:
            Standardized document response

        Raises:
            HTTPException: On validation or internal errors
        """
        try:
            self.logger.info(f"📨 API Request: POST /documents - name={request.name}")

            # Call the input port (service interface)
            document = self.document_service.create_document(name = request.name)

            self.logger.info(f"✅ API Response: Document created/retrieved - uuid={document.uuid}")

            return DocumentResponse(
                status = "success",
                data = DocumentData.from_entity(document),
                meta = self._create_meta(),
                error = None
            )

        except ValueError as e:
            self.logger.error(f"❌ Validation error: {str(e)}")
            error_response = {
                "status": "error",
                "error": {
                    "code": ErrorCode.VALIDATION_ERROR,
                    "message": "Validation error",
                    "detail": str(e)
                },
                "meta": {
                    "timestamp": datetime.now(UTC).isoformat(),
                    "version": self.VERSION
                }
            }
            raise HTTPException(
                status_code = status.HTTP_400_BAD_REQUEST,
                detail = error_response
            ) from e
        except Exception as e:
            self.logger.error(f"❌ Internal error: {type(e).__name__} - {str(e)}")
            error_response = {
                "status": "error",
                "error": {
                    "code": ErrorCode.INTERNAL_ERROR,
                    "message": "Internal server error",
                    "detail": f"{type(e).__name__}: {str(e)}"
                },
                "meta": {
                    "timestamp": datetime.now(UTC).isoformat(),
                    "version": self.VERSION
                }
            }
            raise HTTPException(
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail = error_response
            ) from e

    def handle_get_document(self, name: str) -> DocumentResponse:
        """
        Handle get document by name request.

        Args:
            name: Document name to search for

        Returns:
            Standardized document response

        Raises:
            HTTPException: On not found or internal errors
        """
        try:
            self.logger.info(f"📨 API Request: GET /documents/{name}")

            # Call the input port (service interface)
            document = self.document_service.get_document_by_name(name)

            if document is None:
                self.logger.warning(f"⚠️  Document not found: {name}")
                error_response = {
                    "status": "error",
                    "error": {
                        "code": ErrorCode.NOT_FOUND,
                        "message": "Document not found",
                        "detail": f"Document '{name}' does not exist"
                    },
                    "meta": {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "version": self.VERSION
                    }
                }
                raise HTTPException(
                    status_code = status.HTTP_404_NOT_FOUND,
                    detail = error_response
                )

            self.logger.info(f"✅ API Response: Document found - uuid={document.uuid}")

            return DocumentResponse(
                status = "success",
                data = DocumentData.from_entity(document),
                error = None,
                meta = self._create_meta()
            )

        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"❌ Internal error: {type(e).__name__} - {str(e)}")
            error_response = {
                "status": "error",
                "error": {
                    "code": ErrorCode.INTERNAL_ERROR,
                    "message": "Internal server error",
                    "detail": f"{type(e).__name__}: {str(e)}"
                },
                "meta": {
                    "timestamp": datetime.now(UTC).isoformat(),
                    "version": self.VERSION
                }
            }
            raise HTTPException(
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail = error_response
            ) from e

    def handle_list_documents(self) -> DocumentsListResponse:
        """
        Handle list all documents request.

        Returns:
            Standardized documents list response

        Raises:
            HTTPException: On internal errors
        """
        try:
            self.logger.info("📨 API Request: GET /documents")

            # Call the input port (service interface)
            documents = self.document_service.list_all_documents()

            self.logger.info(f"✅ API Response: {len(documents)} documents found")

            document_data_list = [DocumentData.from_entity(ing) for ing in documents]

            return DocumentsListResponse(
                status = "success",
                data = DocumentsListData(
                    documents = document_data_list,
                    count = len(document_data_list)
                ),
                error = None,
                meta = self._create_meta()
            )

        except Exception as e:
            self.logger.error(f"❌ Internal error: {type(e).__name__} - {str(e)}")
            error_response = {
                "status": "error",
                "error": {
                    "code": ErrorCode.INTERNAL_ERROR,
                    "message": "Internal server error",
                    "detail": f"{type(e).__name__}: {str(e)}"
                },
                "meta": {
                    "timestamp": datetime.now(UTC).isoformat(),
                    "version": self.VERSION
                }
            }
            raise HTTPException(
                status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail = error_response
            ) from e
