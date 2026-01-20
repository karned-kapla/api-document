"""
Tests for GetDocumentUseCase.
"""

import pytest
from uuid6 import uuid7

from core.domain.document_entity import DocumentEntity
from core.use_cases.document_get import GetDocumentUseCase
from core.ports.output.logger import LogLevel


class TestGetDocumentUseCase:
    """Test suite for GetDocumentUseCase."""

    def test_get_document_by_name_found(self, repository, logger):
        """Test retrieving an existing document by name."""
        # Setup: Add document to repository
        document = DocumentEntity(name="Tomate")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)
        found = use_case.execute_by_name("Tomate")

        assert found is not None
        assert found.name == "Tomate"
        assert found.uuid == document.uuid

    def test_get_document_by_name_not_found(self, repository, logger):
        """Test retrieving a non-existent document by name."""
        use_case = GetDocumentUseCase(repository, logger)

        found = use_case.execute_by_name("Inexistant")

        assert found is None

    def test_get_document_by_uuid_found(self, repository, logger):
        """Test retrieving an existing document by UUID."""
        # Setup: Add document to repository
        document = DocumentEntity(name="Carotte")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)
        found = use_case.execute_by_uuid(document.uuid)

        assert found is not None
        assert found.uuid == document.uuid
        assert found.name == "Carotte"

    def test_get_document_by_uuid_not_found(self, repository, logger):
        """Test retrieving a non-existent document by UUID."""
        use_case = GetDocumentUseCase(repository, logger)
        random_uuid = uuid7()

        found = use_case.execute_by_uuid(random_uuid)

        assert found is None

    def test_check_exists_returns_true_for_existing(self, repository, logger):
        """Test that check_exists returns True for existing document."""
        # Setup: Add document to repository
        document = DocumentEntity(name="Oignon")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)
        exists = use_case.check_exists("Oignon")

        assert exists is True

    def test_check_exists_returns_false_for_non_existing(self, repository, logger):
        """Test that check_exists returns False for non-existent document."""
        use_case = GetDocumentUseCase(repository, logger)

        exists = use_case.check_exists("Inexistant")

        assert exists is False

    def test_get_document_logs_debug_on_search(self, repository, logger):
        """Test that searching logs debug messages."""
        document = DocumentEntity(name="Ail")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)
        use_case.execute_by_name("Ail")

        debug_logs = logger.get_logs_by_level(LogLevel.DEBUG)
        assert len(debug_logs) > 0
        assert logger.has_log_containing("Ail")

    def test_get_document_logs_found_message(self, repository, logger):
        """Test that finding an document logs success message."""
        document = DocumentEntity(name="Basilic")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)
        use_case.execute_by_name("Basilic")

        assert logger.has_log_containing("Trouvé")

    def test_get_document_logs_not_found_message(self, repository, logger):
        """Test that not finding an document logs appropriate message."""
        use_case = GetDocumentUseCase(repository, logger)
        use_case.execute_by_name("Inexistant")

        assert logger.has_log_containing("Non trouvé")

    def test_get_multiple_documents(self, repository, logger):
        """Test retrieving multiple different documents."""
        document1 = DocumentEntity(name="Pomme")
        document2 = DocumentEntity(name="Poire")
        document3 = DocumentEntity(name="Banane")

        repository.save(document1)
        repository.save(document2)
        repository.save(document3)

        use_case = GetDocumentUseCase(repository, logger)

        found1 = use_case.execute_by_name("Pomme")
        found2 = use_case.execute_by_name("Poire")
        found3 = use_case.execute_by_name("Banane")

        assert found1.name == "Pomme"
        assert found2.name == "Poire"
        assert found3.name == "Banane"

    def test_get_document_with_special_characters(self, repository, logger):
        """Test retrieving document with special characters."""
        document = DocumentEntity(name="Piment d'Espelette")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)
        found = use_case.execute_by_name("Piment d'Espelette")

        assert found is not None
        assert found.name == "Piment d'Espelette"

    def test_get_document_with_unicode(self, repository, logger):
        """Test retrieving document with unicode characters."""
        document = DocumentEntity(name="Café ☕")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)
        found = use_case.execute_by_name("Café ☕")

        assert found is not None
        assert found.name == "Café ☕"

    def test_get_document_case_insensitive(self, repository, logger):
        """Test that document search is case-insensitive."""
        document = DocumentEntity(name="Tomate")
        repository.save(document)

        use_case = GetDocumentUseCase(repository, logger)

        found_exact = use_case.execute_by_name("Tomate")
        found_lower = use_case.execute_by_name("tomate")
        found_upper = use_case.execute_by_name("TOMATE")

        # All should find the same document (case insensitive)
        assert found_exact is not None
        assert found_lower is not None
        assert found_upper is not None
        assert found_exact.uuid == found_lower.uuid == found_upper.uuid

    def test_check_exists_with_empty_repository(self, repository, logger):
        """Test check_exists with empty repository."""
        use_case = GetDocumentUseCase(repository, logger)

        exists = use_case.check_exists("Anything")

        assert exists is False

    def test_get_by_uuid_with_multiple_documents(self, repository, logger):
        """Test retrieving by UUID when multiple documents exist."""
        document1 = DocumentEntity(name="Thym")
        document2 = DocumentEntity(name="Romarin")
        document3 = DocumentEntity(name="Persil")

        repository.save(document1)
        repository.save(document2)
        repository.save(document3)

        use_case = GetDocumentUseCase(repository, logger)

        found = use_case.execute_by_uuid(document2.uuid)

        assert found is not None
        assert found.name == "Romarin"
        assert found.uuid == document2.uuid

