"""Port input for document operations.

This port defines the contract for document management operations
that can be called by primary adapters (CLI, API, Events, etc.).
"""

from abc import ABC, abstractmethod

from uuid6 import UUID

from core.domain.document_entity import DocumentEntity


class DocumentService(ABC):
    """Port input interface for document service operations.

    This interface defines all the operations available for managing documents.
    Primary adapters (CLI, API, Event consumers) depend on this interface,
    and use cases implement it.

    Benefits of this abstraction:
    - Decouples primary adapters from concrete use case implementations
    - Allows multiple implementations (simple, validated, cached, etc.)
    - Easier to mock in adapter tests
    - Clear contract for what the core domain offers
    """

    @abstractmethod
    def create_document(self, name: str) -> DocumentEntity:
        """Create a new document.

        Args:
            name: The name of the document to create.

        Returns:
            The created document entity (or existing one if already exists).

        Raises:
            ValueError: If the name is invalid.
        """
        raise NotImplementedError

    @abstractmethod
    def get_document_by_name(self, name: str) -> DocumentEntity | None:
        """Retrieve an document by its name.

        Args:
            name: The name of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        raise NotImplementedError

    @abstractmethod
    def get_document_by_uuid(self, uuid: UUID) -> DocumentEntity | None:
        """Retrieve an document by its UUID.

        Args:
            uuid: The UUID of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        raise NotImplementedError

    @abstractmethod
    def list_all_documents(self) -> list[DocumentEntity]:
        """Retrieve all documents.

        Returns:
            A list of all document entities.
        """
        raise NotImplementedError

    @abstractmethod
    def document_exists(self, name: str) -> bool:
        """Check if an document exists.

        Args:
            name: The name to check.

        Returns:
            True if an document with this name exists, False otherwise.
        """
        raise NotImplementedError
