"""RabbitMQ Document Service adapter."""

from .config import RabbitmqConfig
from .dtos import (
    CreateDocumentMessage,
    CreateDocumentResponse,
    GetDocumentMessage,
    GetDocumentResponse,
    DocumentData,
    ListDocumentsMessage,
    ListDocumentsResponse,
    RabbitmqMessage,
    RabbitmqResponse,
)
from .handlers import DocumentMessageHandler
from .message_router import MessageRouter
from .rabbitmq_document_adapter import RabbitmqDocumentAdapter

__all__ = [
    "RabbitmqDocumentAdapter",
    "DocumentMessageHandler",
    "MessageRouter",
    "RabbitmqConfig",
    "RabbitmqMessage",
    "CreateDocumentMessage",
    "GetDocumentMessage",
    "ListDocumentsMessage",
    "DocumentData",
    "RabbitmqResponse",
    "CreateDocumentResponse",
    "GetDocumentResponse",
    "ListDocumentsResponse"
]
