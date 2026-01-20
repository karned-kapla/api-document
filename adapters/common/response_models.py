"""
Standardized response models shared across all adapters.

This module provides a consistent response format for all API adapters
(FastAPI, RabbitMQ, CLI) to ensure uniformity and predictability.
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar

from pydantic import BaseModel, ConfigDict, Field

# Generic type for data payload
T = TypeVar('T')


class ResponseMeta(BaseModel):
    """Metadata for API responses."""
    timestamp: str = Field(..., description = "ISO 8601 timestamp of the response")
    version: str = Field(..., description = "API version")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "timestamp": "2025-12-08T10:30:00Z",
                "version": "2.0.0"
            }
        }
    )


class ErrorDetail(BaseModel):
    """Detailed error information."""
    code: str = Field(..., description = "Error code")
    message: str = Field(..., description = "Human-readable error message")
    detail: str | None = Field(None, description = "Additional error details")

    model_config = ConfigDict(
        json_schema_extra = {
            "example": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid input provided",
                "detail": "Name must be between 1 and 200 characters"
            }
        }
    )


class StandardResponse[T](BaseModel):
    """
    Standard response format for all API operations.

    This ensures consistency across all adapters (FastAPI, RabbitMQ, CLI).
    """
    status: str = Field(..., description = "Response status: 'success' or 'error'")
    data: T | None = Field(None, description = "Response data (present on success)")
    error: ErrorDetail | None = Field(None, description = "Error details (present on error)")
    meta: ResponseMeta = Field(..., description = "Response metadata")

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


@dataclass
class DataclassResponseMeta:
    """Dataclass version of ResponseMeta for non-Pydantic contexts."""
    timestamp: str
    version: str

    def to_dict(self) -> dict[str, str]:
        """Convert to dictionary."""
        return {
            "timestamp": self.timestamp,
            "version": self.version
        }


@dataclass
class DataclassErrorDetail:
    """Dataclass version of ErrorDetail for non-Pydantic contexts."""
    code: str
    message: str
    detail: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "code": self.code,
            "message": self.message
        }
        if self.detail is not None:
            result["detail"] = self.detail
        return result


@dataclass
class DataclassStandardResponse:
    """
    Dataclass version of StandardResponse for RabbitMQ and other non-Pydantic contexts.
    """
    status: str
    data: dict[str, Any] | None = None
    error: DataclassErrorDetail | None = None
    meta: DataclassResponseMeta | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        response: dict[str, Any] = {"status": self.status}

        if self.data is not None:
            response["data"] = self.data

        if self.error is not None:
            response["error"] = self.error.to_dict()

        if self.meta is not None:
            response["meta"] = self.meta.to_dict()

        return response

    @classmethod
    def success(
            cls,
            data: Any,
            version: str = "2.0.0"
    ) -> "DataclassStandardResponse":
        """
        Create a success response.

        Args:
            data: Response data
            version: API version

        Returns:
            Success response
        """
        return cls(
            status = "success",
            data = data,
            meta = DataclassResponseMeta(
                timestamp = datetime.now(UTC).isoformat(),
                version = version
            )
        )

    @classmethod
    def create_error(
            cls,
            code: str,
            message: str,
            detail: str | None = None,
            version: str = "2.0.0"
    ) -> "DataclassStandardResponse":
        """
        Create an error response.

        Args:
            code: Error code
            message: Error message
            detail: Additional error details
            version: API version

        Returns:
            Error response
        """
        return cls(
            status = "error",
            error = DataclassErrorDetail(
                code = code,
                message = message,
                detail = detail
            ),
            meta = DataclassResponseMeta(
                timestamp = datetime.now(UTC).isoformat(),
                version = version
            )
        )


class ResponseBuilder:
    """Helper class to build standardized responses."""

    def __init__(self, version: str = "2.0.0"):
        """
        Initialize the response builder.

        Args:
            version: API version
        """
        self.version = version

    def success(self, data: Any) -> dict[str, Any]:
        """
        Build a success response.

        Args:
            data: Response data

        Returns:
            Success response dictionary
        """
        return {
            "status": "success",
            "data": data,
            "meta": {
                "timestamp": datetime.now(UTC).isoformat(),
                "version": self.version
            }
        }

    def build_error(
            self,
            code: str,
            message: str,
            detail: str | None = None
    ) -> dict[str, Any]:
        """
        Build an error response.

        Args:
            code: Error code
            message: Error message
            detail: Additional error details

        Returns:
            Error response dictionary
        """
        error_data = {
            "code": code,
            "message": message
        }
        if detail is not None:
            error_data["detail"] = detail

        return {
            "status": "error",
            "error": error_data,
            "meta": {
                "timestamp": datetime.now(UTC).isoformat(),
                "version": self.version
            }
        }


# Error codes constants
class ErrorCode:
    """Standard error codes."""
    VALIDATION_ERROR = "VALIDATION_ERROR"
    NOT_FOUND = "NOT_FOUND"
    ALREADY_EXISTS = "ALREADY_EXISTS"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    INVALID_INPUT = "INVALID_INPUT"
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
