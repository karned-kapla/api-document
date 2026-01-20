"""Port interface for document repository operations.

This port defines the contract for reading and writing documents
to/from a persistent storage system.
"""

from abc import ABC, abstractmethod

from uuid6 import UUID

from core.domain.document_entity import DocumentEntity


class DocumentRepository(ABC):
    """Port interface for document repository operations (read and write)."""

    @abstractmethod
    def save(self, document: DocumentEntity) -> None:
        """Save an document to the repository.

        Args:
            document: The document entity to save.
        """
        raise NotImplementedError

    @abstractmethod
    def find_by_name(self, name: str) -> DocumentEntity | None:
        """Find an document by its name.

        Args:
            name: The name of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        raise NotImplementedError

    @abstractmethod
    def find_by_uuid(self, uuid: UUID) -> DocumentEntity | None:
        """Find an document by its UUID.

        Args:
            uuid: The UUID of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        raise NotImplementedError

    @abstractmethod
    def exists_by_name(self, name: str) -> bool:
        """Check if an document with the given name exists.

        Args:
            name: The name to check.

        Returns:
            True if an document with this name exists, False otherwise.
        """
        raise NotImplementedError

    @abstractmethod
    def find_all(self) -> list[DocumentEntity]:
        """Find all documents.

        Returns:
            A list of all document entities.
        """
        raise NotImplementedError
