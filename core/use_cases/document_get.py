"""Use case for retrieving an document."""

from uuid6 import UUID

from core.domain.document_entity import DocumentEntity
from core.ports.output.document_repository import DocumentRepository
from core.ports.output.logger import Logger


class GetDocumentUseCase:
    """Use case for retrieving an existing document.

    This use case handles the business logic for document retrieval:
    - Search by name or UUID
    - Logging and tracking

    Responsibilities:
        - Query coordination
        - Result logging

    Dependencies:
        document_repository (DocumentRepository): For data retrieval.
        logger (Logger): For operation tracking.
    """

    def __init__(self,
                 document_repository: DocumentRepository,
                 logger: Logger):
        """Initialize the use case.

        Args:
            document_repository: Repository for document data.
            logger: Logger for operation tracking.
        """
        self.document_repository = document_repository
        self.logger = logger

    def execute_by_name(self, name: str) -> DocumentEntity | None:
        """Retrieve an document by its name.

        Args:
            name: The name of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        self.logger.debug(f"🔍 [GetDocument] Recherche par nom: {name}")

        document = self.document_repository.find_by_name(name)

        if document:
            self.logger.debug(f"✅ [GetDocument] Trouvé: {document.uuid}")
        else:
            self.logger.debug(f"❌ [GetDocument] Non trouvé: {name}")

        return document

    def execute_by_uuid(self, uuid: UUID) -> DocumentEntity | None:
        """Retrieve an document by its UUID.

        Args:
            uuid: The UUID of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        self.logger.debug(f"🔍 [GetDocument] Recherche par UUID: {uuid}")

        document = self.document_repository.find_by_uuid(uuid)

        if document:
            self.logger.debug(f"✅ [GetDocument] Trouvé: {document.name}")
        else:
            self.logger.debug(f"❌ [GetDocument] Non trouvé: {uuid}")

        return document

    def check_exists(self, name: str) -> bool:
        """Check if an document exists.

        Args:
            name: The name to check.

        Returns:
            True if an document with this name exists, False otherwise.
        """
        exists = self.document_repository.exists_by_name(name)
        self.logger.debug(f"🔍 [GetDocument] Existe '{name}': {exists}")
        return exists
