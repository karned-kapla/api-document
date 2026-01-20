"""
Tests for ListDocumentsUseCase.
"""

import pytest

from core.domain.document_entity import DocumentEntity
from core.use_cases.document_list import ListDocumentsUseCase
from core.ports.output.logger import LogLevel


class TestListDocumentsUseCase:
    """Test suite for ListDocumentsUseCase."""

    def test_list_documents_empty_repository(self, repository, logger):
        """Test listing documents when repository is empty."""
        use_case = ListDocumentsUseCase(repository, logger)

        documents = use_case.execute()

        assert documents == []
        assert len(documents) == 0

    def test_list_documents_with_one_document(self, repository, logger):
        """Test listing documents with one document in repository."""
        document = DocumentEntity(name="Tomate")
        repository.save(document)

        use_case = ListDocumentsUseCase(repository, logger)
        documents = use_case.execute()

        assert len(documents) == 1
        assert documents[0].name == "Tomate"
        assert documents[0].uuid == document.uuid

    def test_list_documents_with_multiple_documents(self, repository, logger):
        """Test listing documents with multiple documents in repository."""
        document1 = DocumentEntity(name="Carotte")
        document2 = DocumentEntity(name="Oignon")
        document3 = DocumentEntity(name="Ail")

        repository.save(document1)
        repository.save(document2)
        repository.save(document3)

        use_case = ListDocumentsUseCase(repository, logger)
        documents = use_case.execute()

        assert len(documents) == 3
        names = [ing.name for ing in documents]
        assert "Carotte" in names
        assert "Oignon" in names
        assert "Ail" in names

    def test_list_documents_returns_list_type(self, repository, logger):
        """Test that list_documents returns a list."""
        use_case = ListDocumentsUseCase(repository, logger)

        documents = use_case.execute()

        assert isinstance(documents, list)

    def test_list_documents_logs_debug(self, repository, logger):
        """Test that listing documents logs debug messages."""
        use_case = ListDocumentsUseCase(repository, logger)

        use_case.execute()

        debug_logs = logger.get_logs_by_level(LogLevel.DEBUG)
        assert len(debug_logs) > 0

    def test_list_documents_logs_count(self, repository, logger):
        """Test that listing logs the count of documents found."""
        document1 = DocumentEntity(name="Pomme")
        document2 = DocumentEntity(name="Poire")

        repository.save(document1)
        repository.save(document2)

        use_case = ListDocumentsUseCase(repository, logger)
        use_case.execute()

        assert logger.has_log_containing("2")
        assert logger.has_log_containing("trouvé")

    def test_list_documents_returns_all_document_entities(self, repository, logger):
        """Test that all returned items are DocumentEntity instances."""
        document1 = DocumentEntity(name="Basilic")
        document2 = DocumentEntity(name="Thym")
        document3 = DocumentEntity(name="Romarin")

        repository.save(document1)
        repository.save(document2)
        repository.save(document3)

        use_case = ListDocumentsUseCase(repository, logger)
        documents = use_case.execute()

        assert all(isinstance(ing, DocumentEntity) for ing in documents)

    def test_list_documents_with_special_characters(self, repository, logger):
        """Test listing documents with special characters in names."""
        document1 = DocumentEntity(name="Piment d'Espelette")
        document2 = DocumentEntity(name="Café ☕")

        repository.save(document1)
        repository.save(document2)

        use_case = ListDocumentsUseCase(repository, logger)
        documents = use_case.execute()

        assert len(documents) == 2
        names = [ing.name for ing in documents]
        assert "Piment d'Espelette" in names
        assert "Café ☕" in names

    def test_list_documents_after_adding_more(self, repository, logger):
        """Test that list updates after adding more documents."""
        document1 = DocumentEntity(name="Persil")
        repository.save(document1)

        use_case = ListDocumentsUseCase(repository, logger)
        documents_first = use_case.execute()
        assert len(documents_first) == 1

        # Add more documents
        document2 = DocumentEntity(name="Coriandre")
        document3 = DocumentEntity(name="Menthe")
        repository.save(document2)
        repository.save(document3)

        documents_second = use_case.execute()
        assert len(documents_second) == 3

    def test_list_documents_contains_correct_data(self, repository, logger):
        """Test that listed documents contain correct name and UUID data."""
        document = DocumentEntity(name="Cumin")
        repository.save(document)

        use_case = ListDocumentsUseCase(repository, logger)
        documents = use_case.execute()

        found = documents[0]
        assert found.name == "Cumin"
        assert found.uuid == document.uuid

    def test_list_documents_with_large_dataset(self, repository, logger):
        """Test listing documents with a larger number of items."""
        # Create 50 documents
        for i in range(50):
            document = DocumentEntity(name=f"Document_{i}")
            repository.save(document)

        use_case = ListDocumentsUseCase(repository, logger)
        documents = use_case.execute()

        assert len(documents) == 50
        assert all(isinstance(ing, DocumentEntity) for ing in documents)

    def test_list_documents_does_not_modify_repository(self, repository, logger):
        """Test that listing documents doesn't modify the repository."""
        document1 = DocumentEntity(name="Original1")
        document2 = DocumentEntity(name="Original2")

        repository.save(document1)
        repository.save(document2)

        use_case = ListDocumentsUseCase(repository, logger)

        # Call execute multiple times
        use_case.execute()
        use_case.execute()
        use_case.execute()

        # Repository should still have same count
        assert repository.count() == 2

