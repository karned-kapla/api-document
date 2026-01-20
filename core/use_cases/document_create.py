"""Use case for creating a new document."""

from core.domain.document_entity import DocumentEntity
from core.ports.output.document_repository import DocumentRepository
from core.ports.output.logger import Logger


class CreateDocumentUseCase:
    """Use case for creating and persisting a new document.

    This use case handles the business logic for document creation:
    - Validates the document name
    - Checks if document already exists (idempotency)
    - Creates new document entity
    - Persists to repository

    Responsibilities:
        - Business logic validation
        - Duplicate checking
        - Entity creation
        - Persistence coordination

    Dependencies:
        document_repository (DocumentRepository): For persistence operations.
        logger (Logger): For operation tracking and debugging.
    """

    def __init__(self,
                 document_repository: DocumentRepository,
                 logger: Logger):
        """Initialize the use case.

        Args:
            document_repository: Repository for document persistence.
            logger: Logger for operation tracking.
        """
        self.document_repository = document_repository
        self.logger = logger

    def execute(self, name: str) -> DocumentEntity:
        """Execute the document creation use case.

        Args:
            name: The name of the document to create.

        Returns:
            The created document entity (or existing one if already exists).

        Raises:
            ValueError: If the name is invalid (empty, too long, etc.).
        """
        self.logger.info("🚀 [CreateDocument] Démarrage")
        self.logger.info(f"📝 [CreateDocument] Nom: {name}")

        # Validate input
        if not name or not name.strip():
            self.logger.error("❌ [CreateDocument] Nom invalide (vide)")
            raise ValueError("Le nom de l'ingrédient ne peut pas être vide")

        name = name.strip()

        if len(name) > 200:
            self.logger.error(f"❌ [CreateDocument] Nom trop long ({len(name)} caractères)")
            raise ValueError("Le nom de l'ingrédient ne peut pas dépasser 200 caractères")

        # Check if document already exists (idempotency)
        if self.document_repository.exists_by_name(name):
            self.logger.warning(f"⚠️  [CreateDocument] L'ingrédient '{name}' existe déjà")
            existing = self.document_repository.find_by_name(name)
            self.logger.info(f"✅ [CreateDocument] Ingrédient existant retourné: {existing.uuid}")
            return existing

        # Create new document entity
        document = DocumentEntity(name = name)
        self.logger.info(f"✨ [CreateDocument] Nouvelle entité créée: {document.uuid}")

        # Persist the document
        self.document_repository.save(document)
        self.logger.info("💾 [CreateDocument] Ingrédient persisté avec succès")

        self.logger.info("🎯 [CreateDocument] Terminé avec succès")
        return document