"""Implementation of the DocumentService port.

This module provides the concrete implementation of the document service,
coordinating between individual use cases and acting as a facade.
"""

from uuid6 import UUID

from core.domain.document_entity import DocumentEntity
from core.ports.input.document_service import DocumentService
from core.ports.output.logger import Logger

# Import individual use cases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class DocumentUseCases(DocumentService):
    """Implementation of the DocumentService port.

    This class acts as a facade that coordinates individual use cases.
    Each use case is responsible for a specific business operation.

    Architecture:
        DocumentServiceImpl (Facade/Coordinator)
            ├── CreateDocumentUseCase
            ├── GetDocumentUseCase
            └── ListDocumentsUseCase

    Benefits:
        - Each use case is independently testable
        - Single Responsibility Principle
        - Easy to add new operations
        - Clear separation of concerns
    """

    def __init__(self,
                create_usecase: CreateDocumentUseCase,
                get_usecase: GetDocumentUseCase,
                list_usecase: ListDocumentsUseCase,
                 logger: Logger):
        """Initialize the service with its dependencies.

        Args:
            document_repository: Repository for document persistence.
            logger: Logger for operation tracking.
        """
        self.logger = logger
        self._create_usecase = create_usecase
        self._list_usecase = list_usecase
        self._get_usecase = get_usecase

    def create_document(self, name: str) -> DocumentEntity:
        """Create a new document.

        Delegates to CreateDocumentUseCase.

        Args:
            name: The name of the document to create.

        Returns:
            The created document entity (or existing one if already exists).

        Raises:
            ValueError: If the name is invalid.
        """
        return self._create_usecase.execute(name = name)

    def get_document_by_name(self, name: str) -> DocumentEntity | None:
        """Retrieve an document by its name.

        Delegates to GetDocumentUseCase.

        Args:
            name: The name of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        return self._get_usecase.execute_by_name(name = name)

    def get_document_by_uuid(self, uuid: UUID) -> DocumentEntity | None:
        """Retrieve an document by its UUID.

        Delegates to GetDocumentUseCase.

        Args:
            uuid: The UUID of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        return self._get_usecase.execute_by_uuid(uuid = uuid)

    def list_all_documents(self) -> list[DocumentEntity]:
        """Retrieve all documents.

        Delegates to ListDocumentsUseCase.

        Returns:
            A list of all document entities.
        """
        return self._list_usecase.execute()

    def document_exists(self, name: str) -> bool:
        """Check if an document exists.

        Delegates to GetDocumentUseCase.

        Args:
            name: The name to check.

        Returns:
            True if an document with this name exists, False otherwise.
        """
        return self._get_usecase.check_exists(name = name)
