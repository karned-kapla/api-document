"""
Tests for DocumentUseCases (DocumentService implementation).
"""

import pytest
from uuid6 import uuid7

from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestDocumentUseCases:
    """Test suite for DocumentUseCases (facade/service implementation)."""

    @pytest.fixture
    def document_service(self, repository, logger):
        """Create a complete DocumentUseCases instance with all dependencies."""
        create_usecase = CreateDocumentUseCase(repository, logger)
        get_usecase = GetDocumentUseCase(repository, logger)
        list_usecase = ListDocumentsUseCase(repository, logger)

        return DocumentUseCases(
            create_usecase=create_usecase,
            get_usecase=get_usecase,
            list_usecase=list_usecase,
            logger=logger
        )

    def test_create_document_delegates_to_create_usecase(self, document_service, repository):
        """Test that create_document delegates to CreateDocumentUseCase."""
        document = document_service.create_document("Tomate")

        assert document.name == "Tomate"
        assert repository.count() == 1

    def test_get_document_by_name_delegates_to_get_usecase(self, document_service, repository):
        """Test that get_document_by_name delegates to GetDocumentUseCase."""
        # Setup: Create an document
        document_service.create_document("Carotte")

        # Retrieve it
        found = document_service.get_document_by_name("Carotte")

        assert found is not None
        assert found.name == "Carotte"

    def test_get_document_by_uuid_delegates_to_get_usecase(self, document_service, repository):
        """Test that get_document_by_uuid delegates to GetDocumentUseCase."""
        # Setup: Create an document
        created = document_service.create_document("Oignon")

        # Retrieve it by UUID
        found = document_service.get_document_by_uuid(created.uuid)

        assert found is not None
        assert found.uuid == created.uuid
        assert found.name == "Oignon"

    def test_list_all_documents_delegates_to_list_usecase(self, document_service):
        """Test that list_all_documents delegates to ListDocumentsUseCase."""
        # Create some documents
        document_service.create_document("Ail")
        document_service.create_document("Basilic")
        document_service.create_document("Thym")

        # List them
        documents = document_service.list_all_documents()

        assert len(documents) == 3
        names = [ing.name for ing in documents]
        assert "Ail" in names
        assert "Basilic" in names
        assert "Thym" in names

    def test_create_document_with_validation_error(self, document_service, repository):
        """Test that validation errors from create usecase are propagated."""
        with pytest.raises(ValueError) as exc_info:
            document_service.create_document("")

        assert "vide" in str(exc_info.value).lower()
        assert repository.count() == 0

    def test_get_non_existent_document_returns_none(self, document_service):
        """Test that getting non-existent document returns None."""
        found = document_service.get_document_by_name("Inexistant")

        assert found is None

    def test_list_empty_repository_returns_empty_list(self, document_service):
        """Test that listing empty repository returns empty list."""
        documents = document_service.list_all_documents()

        assert documents == []

    def test_full_workflow_create_get_list(self, document_service):
        """Test complete workflow: create, get, and list documents."""
        # 1. Create documents
        created1 = document_service.create_document("Pomme")
        created2 = document_service.create_document("Poire")
        created3 = document_service.create_document("Banane")

        # 2. Get individual documents
        found1 = document_service.get_document_by_name("Pomme")
        found2 = document_service.get_document_by_uuid(created2.uuid)

        assert found1 is not None
        assert found1.uuid == created1.uuid
        assert found2 is not None
        assert found2.name == "Poire"

        # 3. List all documents
        all_documents = document_service.list_all_documents()

        assert len(all_documents) == 3
        names = [ing.name for ing in all_documents]
        assert "Pomme" in names
        assert "Poire" in names
        assert "Banane" in names

    def test_create_duplicate_document_idempotency(self, document_service, repository):
        """Test idempotency: creating duplicate returns existing document."""
        # Create first time
        first = document_service.create_document("Persil")

        # Create again
        second = document_service.create_document("Persil")

        # Should be the same document
        assert first.uuid == second.uuid
        assert repository.count() == 1

    def test_create_multiple_get_one(self, document_service):
        """Test creating multiple documents and retrieving one specific."""
        document_service.create_document("Romarin")
        document_service.create_document("Sauge")
        target = document_service.create_document("Lavande")
        document_service.create_document("Menthe")

        found = document_service.get_document_by_name("Lavande")

        assert found is not None
        assert found.uuid == target.uuid
        assert found.name == "Lavande"

    def test_service_with_special_characters(self, document_service):
        """Test service with documents containing special characters."""
        created = document_service.create_document("Piment d'Espelette")
        found = document_service.get_document_by_name("Piment d'Espelette")

        assert found is not None
        assert found.uuid == created.uuid

        all_documents = document_service.list_all_documents()
        assert len(all_documents) == 1
        assert all_documents[0].name == "Piment d'Espelette"

    def test_service_with_unicode(self, document_service):
        """Test service with unicode characters."""
        created = document_service.create_document("Café ☕")
        found = document_service.get_document_by_uuid(created.uuid)

        assert found is not None
        assert found.name == "Café ☕"

    def test_get_by_wrong_uuid_returns_none(self, document_service):
        """Test that getting by non-existent UUID returns None."""
        document_service.create_document("Exists")

        random_uuid = uuid7()
        found = document_service.get_document_by_uuid(random_uuid)

        assert found is None

    def test_create_then_list_preserves_data(self, document_service):
        """Test that data is preserved through create and list operations."""
        created1 = document_service.create_document("Curcuma")
        created2 = document_service.create_document("Gingembre")

        listed = document_service.list_all_documents()

        # Find created documents in list
        found_curcuma = next((ing for ing in listed if ing.name == "Curcuma"), None)
        found_gingembre = next((ing for ing in listed if ing.name == "Gingembre"), None)

        assert found_curcuma is not None
        assert found_curcuma.uuid == created1.uuid
        assert found_gingembre is not None
        assert found_gingembre.uuid == created2.uuid

    def test_service_handles_trimmed_names(self, document_service):
        """Test that service properly handles trimmed document names."""
        created = document_service.create_document("  Coriandre  ")

        # Name should be trimmed in repository
        found = document_service.get_document_by_name("Coriandre")
        assert found is not None
        assert found.uuid == created.uuid

        # Original with spaces should not be found
        found_with_spaces = document_service.get_document_by_name("  Coriandre  ")
        assert found_with_spaces is None

    def test_integration_scenario_multiple_operations(self, document_service):
        """Test realistic scenario with multiple operations in sequence."""
        # Start with empty repository
        initial_list = document_service.list_all_documents()
        assert len(initial_list) == 0

        # Create first batch
        ing1 = document_service.create_document("Tomate")
        ing2 = document_service.create_document("Concombre")

        # List should show 2
        list1 = document_service.list_all_documents()
        assert len(list1) == 2

        # Get one by name
        found = document_service.get_document_by_name("Tomate")
        assert found.uuid == ing1.uuid

        # Try to create duplicate (idempotency)
        duplicate = document_service.create_document("Tomate")
        assert duplicate.uuid == ing1.uuid

        # List should still show 2 (no duplicate)
        list2 = document_service.list_all_documents()
        assert len(list2) == 2

        # Create third document
        ing3 = document_service.create_document("Poivron")

        # Final list should show 3
        final_list = document_service.list_all_documents()
        assert len(final_list) == 3

        # Get by UUID should work
        found_by_uuid = document_service.get_document_by_uuid(ing3.uuid)
        assert found_by_uuid.name == "Poivron"

