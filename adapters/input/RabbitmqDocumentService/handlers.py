"""
Message handlers for the RabbitMQ adapter.

This module contains all business logic for handling RabbitMQ messages.
"""

from typing import Any

from adapters.common.response_models import DataclassStandardResponse, ErrorCode
from core.ports.output.logger import LogLevel

from .dtos import CreateDocumentMessage, GetDocumentMessage


class DocumentMessageHandler:
    """
    Handler for document-related RabbitMQ messages.

    This class contains the business logic for processing RabbitMQ messages
    and coordinating with the application core.
    """

    VERSION = "2.0.0"

    def __init__(self, logger, document_service):
        """
        Initialize the message handler.

        Args:
            container: Dependency injection container
        """
        self.logger = logger
        self.document_service = document_service
        self.adapter = None  # Will be set by adapter

    def set_adapter(self, adapter):
        """Set the adapter reference for publishing events."""
        self.adapter = adapter

    def handle_create_document(self, data: dict[str, Any]) -> DataclassStandardResponse:
        """
        Handle 'create' command.

        Args:
            data: Command data containing 'name'

        Returns:
            Standardized response for RabbitMQ
        """
        try:
            # Validate message
            message = CreateDocumentMessage.from_dict(data)

            if not message.name:
                return DataclassStandardResponse.create_error(
                    code = ErrorCode.VALIDATION_ERROR,
                    message = "Validation error",
                    detail = "Missing 'name' field",
                    version = self.VERSION
                )

            self.logger.log(LogLevel.INFO, f"📨 RabbitMQ: Creating document: {message.name}")

            # Call the input port (service interface)
            document = self.document_service.create_document(name = message.name)

            self.logger.log(
                LogLevel.INFO,
                f"✅ RabbitMQ: Document created/retrieved: {document.name} (UUID: {document.uuid})"
            )

            # Publish event
            if self.adapter:
                # Create async task to publish event (fire and forget)
                import asyncio
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.create_task(self.adapter.publish_event('created', {
                            "uuid": str(document.uuid),
                            "name": document.name
                        }))
                except RuntimeError:
                    # If no event loop, skip event publishing (shouldn't happen in normal operation)
                    pass

            return DataclassStandardResponse.success(
                data = {
                    "uuid": str(document.uuid),
                    "name": document.name
                },
                version = self.VERSION
            )

        except ValueError as e:
            self.logger.log(LogLevel.ERROR, f"❌ Validation error: {str(e)}")
            return DataclassStandardResponse.create_error(
                code = ErrorCode.VALIDATION_ERROR,
                message = "Validation error",
                detail = str(e),
                version = self.VERSION
            )
        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Internal error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
            return DataclassStandardResponse.create_error(
                code = ErrorCode.INTERNAL_ERROR,
                message = "Internal server error",
                detail = f"{type(e).__name__}: {str(e)}",
                version = self.VERSION
            )

    def handle_get_document(self, data: dict[str, Any]) -> DataclassStandardResponse:
        """
        Handle 'get' command.

        Args:
            data: Command data containing 'name'

        Returns:
            Standardized response for RabbitMQ
        """
        try:
            # Validate message
            message = GetDocumentMessage.from_dict(data)

            if not message.name:
                return DataclassStandardResponse.create_error(
                    code = ErrorCode.VALIDATION_ERROR,
                    message = "Validation error",
                    detail = "Missing 'name' field",
                    version = self.VERSION
                )

            self.logger.log(LogLevel.INFO, f"📨 RabbitMQ: Getting document: {message.name}")

            # Call the input port (service interface)
            document = self.document_service.get_document_by_name(message.name)

            if document is None:
                self.logger.log(LogLevel.WARNING, f"⚠️  Document not found: {message.name}")
                return DataclassStandardResponse.create_error(
                    code = ErrorCode.NOT_FOUND,
                    message = "Document not found",
                    detail = f"Document '{message.name}' does not exist",
                    version = self.VERSION
                )

            self.logger.log(
                LogLevel.INFO,
                f"✅ RabbitMQ: Document found: {document.name} (UUID: {document.uuid})"
            )

            return DataclassStandardResponse.success(
                data = {
                    "uuid": str(document.uuid),
                    "name": document.name
                },
                version = self.VERSION
            )

        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Internal error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
            return DataclassStandardResponse.create_error(
                code = ErrorCode.INTERNAL_ERROR,
                message = "Internal server error",
                detail = f"{type(e).__name__}: {str(e)}",
                version = self.VERSION
            )

    def handle_list_documents(self, data: dict[str, Any]) -> DataclassStandardResponse:
        """
        Handle 'list' command.

        Args:
            data: Command data (unused for list)

        Returns:
            Standardized response for RabbitMQ
        """
        try:
            self.logger.log(LogLevel.INFO, "📨 RabbitMQ: Listing documents")

            # Call the input port (service interface)
            documents = self.document_service.list_all_documents()

            self.logger.log(LogLevel.INFO, f"✅ RabbitMQ: Found {len(documents)} document(s)")

            return DataclassStandardResponse.success(
                data = {
                    "documents": [
                        {
                            "uuid": str(ing.uuid),
                            "name": ing.name
                        }
                        for ing in documents
                    ],
                    "count": len(documents)
                },
                version = self.VERSION
            )

        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Internal error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
            return DataclassStandardResponse.create_error(
                code = ErrorCode.INTERNAL_ERROR,
                message = "Internal server error",
                detail = f"{type(e).__name__}: {str(e)}",
                version = self.VERSION
            )
