"""
Test helpers and utilities for the test suite.

This module provides concrete implementations of ports for testing purposes,
without using mocks. These implementations use in-memory storage.
"""

from typing import Any
from uuid6 import UUID

from core.domain.document_entity import DocumentEntity
from core.ports.output.document_repository import DocumentRepository
from core.ports.output.logger import Logger, LogLevel


class InMemoryDocumentRepository(DocumentRepository):
    """
    In-memory implementation of DocumentRepository for testing.

    This repository stores documents in a dictionary, providing
    a real implementation without external dependencies.
    """

    def __init__(self):
        """Initialize the in-memory repository."""
        self._documents: dict[UUID, DocumentEntity] = {}
        self._documents_by_name: dict[str, DocumentEntity] = {}

    def save(self, document: DocumentEntity) -> None:
        """Save an document to the in-memory store."""
        self._documents[document.uuid] = document
        # Store with lowercase key for case-insensitive lookup
        self._documents_by_name[document.name.lower()] = document

    def find_by_name(self, name: str) -> DocumentEntity | None:
        """Find an document by its name (case insensitive)."""
        return self._documents_by_name.get(name.lower())

    def find_by_uuid(self, uuid: UUID) -> DocumentEntity | None:
        """Find an document by its UUID."""
        return self._documents.get(uuid)

    def exists_by_name(self, name: str) -> bool:
        """Check if an document with the given name exists (case insensitive)."""
        return name.lower() in self._documents_by_name

    def find_all(self) -> list[DocumentEntity]:
        """Find all documents."""
        return list(self._documents.values())

    def clear(self) -> None:
        """Clear all documents (useful for test cleanup)."""
        self._documents.clear()
        self._documents_by_name.clear()

    def count(self) -> int:
        """Return the number of documents stored."""
        return len(self._documents)


class TestLogger(Logger):
    """
    Test implementation of Logger that captures log messages.

    This logger stores all log messages in memory for assertion
    purposes in tests.
    """

    def __init__(self):
        """Initialize the test logger."""
        self.logs: list[dict[str, Any]] = []

    def log(
        self,
        level: LogLevel,
        message: str,
        metadata: dict[str, Any] | None = None
    ) -> None:
        """Capture a log message."""
        self.logs.append({
            "level": level,
            "message": message,
            "metadata": metadata or {}
        })

    def clear(self) -> None:
        """Clear all captured logs."""
        self.logs.clear()

    def get_logs_by_level(self, level: LogLevel) -> list[dict[str, Any]]:
        """Get all logs of a specific level."""
        return [log for log in self.logs if log["level"] == level]

    def has_log_containing(self, text: str) -> bool:
        """Check if any log message contains the given text."""
        return any(text in log["message"] for log in self.logs)

    def count_logs(self) -> int:
        """Return the number of captured logs."""
        return len(self.logs)

