"""CLI Document Service adapter."""

from .cli_document_adapter import CliDocumentAdapter
from .commands import CommandRegistry
from .dtos import (
    CliCommand,
    CliResponse,
    CreateDocumentCommand,
    GetDocumentCommand,
    ListDocumentsCommand,
)
from .handlers import DocumentCommandHandler

__all__ = [
    "CliDocumentAdapter",
    "CommandRegistry",
    "DocumentCommandHandler",
    "CliCommand",
    "CreateDocumentCommand",
    "GetDocumentCommand",
    "ListDocumentsCommand",
    "CliResponse"
]
