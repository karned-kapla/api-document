"""
Data Transfer Objects (DTOs) for the FastAPI adapter.

This module contains all request and response models used by the API.
"""


from pydantic import BaseModel, ConfigDict, Field

from adapters.common.response_models import StandardResponse
from core.domain.document_entity import DocumentEntity


class DocumentCreateRequest(BaseModel):
    """Request model for creating an document."""
    name: str = Field(..., min_length = 1, max_length = 200, description = "Name of the document")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "name": "Tomate"
            }
        }
    )


class DocumentData(BaseModel):
    """Document data model."""
    uuid: str = Field(..., description = "Unique identifier of the document")
    name: str = Field(..., description = "Name of the document")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "uuid": "01923e7f-8a5c-7890-b123-456789abcdef",
                "name": "Tomate"
            }
        }
    )

    @classmethod
    def from_entity(cls, entity: DocumentEntity) -> "DocumentData":
        """Convert an DocumentEntity to document data."""
        return cls(
            uuid = str(entity.uuid),
            name = entity.name
        )


class DocumentResponse(StandardResponse[DocumentData]):
    """Standardized response for a single document."""

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "status": "success",
                "data": {
                    "uuid": "01923e7f-8a5c-7890-b123-456789abcdef",
                    "name": "Tomate"
                },
                "meta": {
                    "timestamp": "2025-12-08T10:30:00Z",
                    "version": "2.0.0"
                }
            }
        }
    )


class DocumentsListData(BaseModel):
    """Data model for documents list."""
    documents: list[DocumentData] = Field(..., description = "List of documents")
    count: int = Field(..., description = "Total count of documents")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "documents": [
                    {
                        "uuid": "01923e7f-8a5c-7890-b123-456789abcdef",
                        "name": "Tomate"
                    }
                ],
                "count": 1
            }
        }
    )


class DocumentsListResponse(StandardResponse[DocumentsListData]):
    """Standardized response for documents list."""

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "status": "success",
                "data": {
                    "documents": [
                        {
                            "uuid": "01923e7f-8a5c-7890-b123-456789abcdef",
                            "name": "Tomate"
                        }
                    ],
                    "count": 1
                },
                "meta": {
                    "timestamp": "2025-12-08T10:30:00Z",
                    "version": "2.0.0"
                }
            }
        }
    )


class ErrorResponse(BaseModel):
    """Standardized error response."""
    status: str
    error: dict
    meta: dict

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "status": "error",
                "error": {
                    "code": "NOT_FOUND",
                    "message": "Document not found",
                    "detail": "Document 'Unknown' does not exist"
                },
                "meta": {
                    "timestamp": "2025-12-08T10:30:00Z",
                    "version": "2.0.0"
                }
            }
        }
    )
