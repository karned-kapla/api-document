"""
Data Transfer Objects (DTOs) for the RabbitMQ adapter.

This module contains all message models used by RabbitMQ communication.
"""

from dataclasses import dataclass
from typing import Any

from adapters.common.response_models import DataclassStandardResponse


@dataclass
class RabbitmqMessage:
    """Base class for RabbitMQ messages."""
    command: str
    data: dict[str, Any]


@dataclass
class CreateDocumentMessage:
    """Message for creating an document."""
    name: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CreateDocumentMessage":
        """Create from dictionary."""
        return cls(name = data.get("name", ""))


@dataclass
class GetDocumentMessage:
    """Message for getting an document by name."""
    name: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GetDocumentMessage":
        """Create from dictionary."""
        return cls(name = data.get("name", ""))


@dataclass
class ListDocumentsMessage:
    """Message for listing all documents."""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ListDocumentsMessage":
        """Create from dictionary."""
        return cls()


@dataclass
class DocumentData:
    """Document data for responses."""
    uuid: str
    name: str

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "uuid": self.uuid,
            "name": self.name
        }


# Type alias for backward compatibility
RabbitmqResponse = DataclassStandardResponse


@dataclass
class CreateDocumentResponse(DataclassStandardResponse):
    """Response for create document command."""
    pass


@dataclass
class GetDocumentResponse(DataclassStandardResponse):
    """Response for get document command."""
    pass


@dataclass
class ListDocumentsResponse(DataclassStandardResponse):
    """Response for list documents command."""
    pass
