"""Use case for listing all documents."""


from core.domain.document_entity import DocumentEntity
from core.ports.output.document_repository import DocumentRepository
from core.ports.output.logger import Logger


class ListDocumentsUseCase:
    """Use case for retrieving all documents.

    This use case handles the business logic for listing documents:
    - Retrieve all from repository
    - Optional filtering/sorting (future)
    - Logging

    Responsibilities:
        - Query coordination
        - Result aggregation
        - Performance tracking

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

    def execute(self) -> list[DocumentEntity]:
        """Retrieve all documents.

        Returns:
            A list of all document entities.
        """
        self.logger.debug("📋 [ListDocuments] Démarrage")

        # Note: Using private method until we add public find_all to repository
        documents = self.document_repository.find_all()

        self.logger.debug(f"✅ [ListDocuments] {len(documents)} ingrédient(s) trouvé(s)")

        return documents
