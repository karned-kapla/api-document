"""
Tests for CreateDocumentUseCase.
"""

import pytest

from core.use_cases.document_create import CreateDocumentUseCase
from core.ports.output.logger import LogLevel


class TestCreateDocumentUseCase:
    """Test suite for CreateDocumentUseCase."""

    def test_create_document_success(self, repository, logger):
        """Test successful document creation."""
        use_case = CreateDocumentUseCase(repository, logger)

        document = use_case.execute("Tomate")

        assert document.name == "Tomate"
        assert document.uuid is not None
        assert repository.count() == 1

    def test_create_document_persists_to_repository(self, repository, logger):
        """Test that created document is persisted to repository."""
        use_case = CreateDocumentUseCase(repository, logger)

        document = use_case.execute("Carotte")

        found = repository.find_by_name("Carotte")
        assert found is not None
        assert found.uuid == document.uuid
        assert found.name == "Carotte"

    def test_create_document_with_empty_name_raises_error(self, repository, logger):
        """Test that creating document with empty name raises ValueError."""
        use_case = CreateDocumentUseCase(repository, logger)

        with pytest.raises(ValueError) as exc_info:
            use_case.execute("")

        assert "vide" in str(exc_info.value).lower()
        assert repository.count() == 0

    def test_create_document_with_whitespace_only_raises_error(self, repository, logger):
        """Test that creating document with whitespace only raises ValueError."""
        use_case = CreateDocumentUseCase(repository, logger)

        with pytest.raises(ValueError) as exc_info:
            use_case.execute("   ")

        assert "vide" in str(exc_info.value).lower()
        assert repository.count() == 0

    def test_create_document_with_too_long_name_raises_error(self, repository, logger):
        """Test that creating document with name > 200 chars raises ValueError."""
        use_case = CreateDocumentUseCase(repository, logger)
        long_name = "A" * 201

        with pytest.raises(ValueError) as exc_info:
            use_case.execute(long_name)

        assert "200" in str(exc_info.value)
        assert repository.count() == 0

    def test_create_document_with_exactly_200_chars_succeeds(self, repository, logger):
        """Test that creating document with exactly 200 chars succeeds."""
        use_case = CreateDocumentUseCase(repository, logger)
        name_200_chars = "A" * 200

        document = use_case.execute(name_200_chars)

        assert document.name == name_200_chars
        assert len(document.name) == 200
        assert repository.count() == 1

    def test_create_document_trims_whitespace(self, repository, logger):
        """Test that document name is trimmed."""
        use_case = CreateDocumentUseCase(repository, logger)

        document = use_case.execute("  Oignon  ")

        assert document.name == "Oignon"
        found = repository.find_by_name("Oignon")
        assert found is not None

    def test_create_existing_document_returns_existing(self, repository, logger):
        """Test idempotency: creating existing document returns the existing one."""
        use_case = CreateDocumentUseCase(repository, logger)

        # Create first time
        document1 = use_case.execute("Ail")
        assert repository.count() == 1

        # Create again with same name
        document2 = use_case.execute("Ail")

        # Should return the same document
        assert document2.uuid == document1.uuid
        assert document2.name == document1.name
        assert repository.count() == 1  # No duplicate

    def test_create_document_logs_info(self, repository, logger):
        """Test that document creation logs info messages."""
        use_case = CreateDocumentUseCase(repository, logger)

        use_case.execute("Basilic")

        info_logs = logger.get_logs_by_level(LogLevel.INFO)
        assert len(info_logs) > 0
        assert logger.has_log_containing("Basilic")

    def test_create_document_logs_error_on_invalid_name(self, repository, logger):
        """Test that validation errors are logged."""
        use_case = CreateDocumentUseCase(repository, logger)

        with pytest.raises(ValueError):
            use_case.execute("")

        error_logs = logger.get_logs_by_level(LogLevel.ERROR)
        assert len(error_logs) > 0

    def test_create_document_logs_warning_on_duplicate(self, repository, logger):
        """Test that duplicate creation logs a warning."""
        use_case = CreateDocumentUseCase(repository, logger)

        use_case.execute("Thym")
        logger.clear()  # Clear logs from first creation

        use_case.execute("Thym")

        warning_logs = logger.get_logs_by_level(LogLevel.WARNING)
        assert len(warning_logs) > 0
        assert logger.has_log_containing("existe déjà")

    def test_create_multiple_documents(self, repository, logger):
        """Test creating multiple different documents."""
        use_case = CreateDocumentUseCase(repository, logger)

        document1 = use_case.execute("Pomme")
        document2 = use_case.execute("Poire")
        document3 = use_case.execute("Banane")

        assert repository.count() == 3
        assert document1.uuid != document2.uuid
        assert document2.uuid != document3.uuid

    def test_create_document_with_special_characters(self, repository, logger):
        """Test creating document with special characters."""
        use_case = CreateDocumentUseCase(repository, logger)

        document = use_case.execute("Piment d'Espelette")

        assert document.name == "Piment d'Espelette"
        found = repository.find_by_name("Piment d'Espelette")
        assert found is not None

    def test_create_document_with_unicode(self, repository, logger):
        """Test creating document with unicode characters."""
        use_case = CreateDocumentUseCase(repository, logger)

        document = use_case.execute("Café ☕")

        assert document.name == "Café ☕"
        assert repository.count() == 1

    def test_create_document_case_insensitive(self, repository, logger):
        """Test that document names are case-insensitive (via repository)."""
        use_case = CreateDocumentUseCase(repository, logger)

        document1 = use_case.execute("tomate")
        document2 = use_case.execute("Tomate")

        # Second should return the first (case insensitive match)
        assert repository.count() == 1
        assert document1.uuid == document2.uuid

