"""Filesystem-based document repository adapter.

This module provides an implementation of DocumentRepository that reads
and writes document data to/from a CSV file.
"""

import csv
import os
from pathlib import Path

from uuid6 import UUID

from core.domain.document_entity import DocumentEntity
from core.ports.output.document_repository import DocumentRepository
from core.ports.output.logger import Logger


def _determine_output_directory(output_dir: str | None) -> str:
    """Determine the output directory path."""
    if output_dir is not None:
        return output_dir

    project_root = Path(__file__).parent.parent.parent.parent
    return str(project_root / "assets")


class FilesystemDocumentRepository(DocumentRepository):
    """Repository for documents stored in a CSV file.

    This adapter implements both read and write operations for documents,
    using a CSV file as the persistent storage backend.
    """

    CSV_FILENAME = "documents.csv"
    CSV_HEADERS = ['uuid', 'name']

    def __init__(self, logger: Logger, output_dir: str | None = None):
        """Initialize the repository.

        Args:
            output_dir: Directory where the CSV file is stored. If None, uses assets/ folder.
            logger: Optional logger for tracking operations.
        """
        self._logger = logger
        self._output_dir = _determine_output_directory(output_dir)
        self._ensure_output_directory_exists()

    def _ensure_output_directory_exists(self) -> None:
        """Create the output directory if it doesn't exist."""
        if not os.path.exists(self._output_dir):
            os.makedirs(self._output_dir)
            if self._logger:
                self._logger.info(
                    "📁 Répertoire de sortie créé",
                    metadata = {"output_dir": self._output_dir}
                )

    def _get_csv_path(self) -> str:
        """Return the full path to the CSV file."""
        return os.path.join(self._output_dir, self.CSV_FILENAME)

    def _read_all_documents(self) -> list[DocumentEntity]:
        """Read all documents from the CSV file."""
        csv_path = self._get_csv_path()

        if not os.path.exists(csv_path):
            return []

        documents = []
        with open(csv_path, encoding = 'utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                document = DocumentEntity(
                    name = row['name'],
                    uuid = UUID(row['uuid'])
                )
                documents.append(document)

        return documents

    def save(self, document: DocumentEntity) -> None:
        """Save an document to the CSV file.

        Args:
            document: The document entity to save.
        """
        csv_path = self._get_csv_path()
        file_exists = os.path.exists(csv_path)

        with open(csv_path, 'a', newline = '', encoding = 'utf-8') as f:
            writer = csv.writer(f)

            if not file_exists:
                writer.writerow(self.CSV_HEADERS)

            writer.writerow([document.uuid, document.name])

        if self._logger:
            self._logger.info(
                "✅ Ingrédient sauvegardé dans le CSV",
                metadata = {
                    "uuid": str(document.uuid),
                    "name": document.name,
                    "csv_path": csv_path
                }
            )

    def find_by_name(self, name: str) -> DocumentEntity | None:
        """Find an document by its name.

        Args:
            name: The name of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        documents = self._read_all_documents()

        for document in documents:
            if document.name.lower() == name.lower():
                if self._logger:
                    self._logger.debug(
                        f"🔍 Ingrédient trouvé: {name}",
                        metadata = {"uuid": str(document.uuid)}
                    )
                return document

        self._logger.debug(f"❌ Ingrédient non trouvé: {name}")

        return None

    def find_by_uuid(self, uuid: UUID) -> DocumentEntity | None:
        """Find an document by its UUID.

        Args:
            uuid: The UUID of the document to find.

        Returns:
            The document entity if found, None otherwise.
        """
        documents = self._read_all_documents()

        for document in documents:
            if document.uuid == uuid:
                if self._logger:
                    self._logger.debug(
                        f"🔍 Ingrédient trouvé: {uuid}",
                        metadata = {"name": document.name}
                    )
                return document

        if self._logger:
            self._logger.debug(f"❌ Ingrédient non trouvé: {uuid}")

        return None

    def exists_by_name(self, name: str) -> bool:
        """Check if an document with the given name exists.

        Args:
            name: The name to check.

        Returns:
            True if an document with this name exists, False otherwise.
        """
        return self.find_by_name(name) is not None

    def find_all(self) -> list[DocumentEntity]:
        """Find all documents.

        Returns:
            A list of all document entities.
        """
        if self._logger:
            self._logger.debug("📋 Récupération de tous les ingrédients")

        documents = self._read_all_documents()

        if self._logger:
            self._logger.debug(f"✅ {len(documents)} ingrédient(s) trouvé(s)")

        return documents
