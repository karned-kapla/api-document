"""
Tests for FilesystemDocumentRepository adapter.
"""

import os
import tempfile
import csv

from uuid6 import uuid7

from core.domain.document_entity import DocumentEntity
from adapters.output.FilesystemDocumentRepository.filesystem_document_repository import FilesystemDocumentRepository
from tests.test_helpers import TestLogger


class TestFilesystemDocumentRepository:
    """Test suite for FilesystemDocumentRepository."""

    def test_repository_creation_with_temp_dir(self):
        """Test creating repository with a temporary directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            assert repository._output_dir == tmpdir
            assert os.path.exists(tmpdir)

    def test_repository_creates_output_directory_if_missing(self):
        """Test that repository creates output directory if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, "new_output")
            logger = TestLogger()

            # Directory should not exist yet
            assert not os.path.exists(new_dir)

            repository = FilesystemDocumentRepository(logger=logger, output_dir=new_dir)

            # Directory should now exist
            assert os.path.exists(new_dir)

    def test_save_document_creates_csv_file(self):
        """Test that saving an document creates the CSV file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Tomate")
            repository.save(document)

            csv_path = os.path.join(tmpdir, "documents.csv")
            assert os.path.exists(csv_path)

    def test_save_document_writes_headers(self):
        """Test that first save writes CSV headers."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Carotte")
            repository.save(document)

            csv_path = os.path.join(tmpdir, "documents.csv")
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)

                assert headers == ['uuid', 'name']

    def test_save_document_writes_data(self):
        """Test that document data is correctly written to CSV."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Oignon")
            repository.save(document)

            csv_path = os.path.join(tmpdir, "documents.csv")
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)

                assert len(rows) == 1
                assert rows[0]['name'] == "Oignon"
                assert rows[0]['uuid'] == str(document.uuid)

    def test_save_multiple_documents(self):
        """Test saving multiple documents."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            ing1 = DocumentEntity(name="Ail")
            ing2 = DocumentEntity(name="Basilic")
            ing3 = DocumentEntity(name="Thym")

            repository.save(ing1)
            repository.save(ing2)
            repository.save(ing3)

            csv_path = os.path.join(tmpdir, "documents.csv")
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)

                assert len(rows) == 3
                names = [row['name'] for row in rows]
                assert "Ail" in names
                assert "Basilic" in names
                assert "Thym" in names

    def test_find_by_name_returns_document(self):
        """Test finding an existing document by name."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Persil")
            repository.save(document)

            found = repository.find_by_name("Persil")

            assert found is not None
            assert found.name == "Persil"
            assert found.uuid == document.uuid

    def test_find_by_name_case_insensitive(self):
        """Test that find_by_name is case insensitive."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Romarin")
            repository.save(document)

            # Try different case variations
            found_lower = repository.find_by_name("romarin")
            found_upper = repository.find_by_name("ROMARIN")
            found_mixed = repository.find_by_name("RoMaRiN")

            assert found_lower is not None
            assert found_upper is not None
            assert found_mixed is not None
            assert found_lower.name == "Romarin"

    def test_find_by_name_not_found_returns_none(self):
        """Test that finding non-existent document returns None."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            found = repository.find_by_name("Inexistant")

            assert found is None

    def test_find_by_name_in_empty_repository(self):
        """Test finding in empty repository returns None."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            found = repository.find_by_name("Anything")

            assert found is None

    def test_find_by_uuid_returns_document(self):
        """Test finding an existing document by UUID."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Menthe")
            repository.save(document)

            found = repository.find_by_uuid(document.uuid)

            assert found is not None
            assert found.uuid == document.uuid
            assert found.name == "Menthe"

    def test_find_by_uuid_not_found_returns_none(self):
        """Test that finding by non-existent UUID returns None."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            random_uuid = uuid7()
            found = repository.find_by_uuid(random_uuid)

            assert found is None

    def test_exists_by_name_returns_true_for_existing(self):
        """Test that exists_by_name returns True for existing document."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Coriandre")
            repository.save(document)

            exists = repository.exists_by_name("Coriandre")

            assert exists is True

    def test_exists_by_name_returns_false_for_non_existing(self):
        """Test that exists_by_name returns False for non-existing document."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            exists = repository.exists_by_name("Inexistant")

            assert exists is False

    def test_exists_by_name_case_insensitive(self):
        """Test that exists_by_name is case insensitive."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Cumin")
            repository.save(document)

            assert repository.exists_by_name("cumin") is True
            assert repository.exists_by_name("CUMIN") is True
            assert repository.exists_by_name("CuMiN") is True

    def test_find_all_returns_all_documents(self):
        """Test that find_all returns all saved documents."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            ing1 = DocumentEntity(name="Pomme")
            ing2 = DocumentEntity(name="Poire")
            ing3 = DocumentEntity(name="Banane")

            repository.save(ing1)
            repository.save(ing2)
            repository.save(ing3)

            all_documents = repository.find_all()

            assert len(all_documents) == 3
            names = [ing.name for ing in all_documents]
            assert "Pomme" in names
            assert "Poire" in names
            assert "Banane" in names

    def test_find_all_empty_repository_returns_empty_list(self):
        """Test that find_all on empty repository returns empty list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            all_documents = repository.find_all()

            assert all_documents == []
            assert len(all_documents) == 0

    def test_find_all_without_csv_file_returns_empty_list(self):
        """Test that find_all returns empty list when CSV doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            # Don't save anything, CSV file won't exist
            all_documents = repository.find_all()

            assert all_documents == []

    def test_save_document_with_special_characters(self):
        """Test saving document with special characters in name."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Piment d'Espelette")
            repository.save(document)

            found = repository.find_by_name("Piment d'Espelette")

            assert found is not None
            assert found.name == "Piment d'Espelette"

    def test_save_document_with_unicode(self):
        """Test saving document with unicode characters."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Café ☕")
            repository.save(document)

            found = repository.find_by_name("Café ☕")

            assert found is not None
            assert found.name == "Café ☕"

    def test_repository_logs_save_operation(self):
        """Test that save operations are logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Sauge")
            repository.save(document)

            assert logger.count_logs() > 0
            assert logger.has_log_containing("sauvegardé")

    def test_repository_logs_find_operations(self):
        """Test that find operations are logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Lavande")
            repository.save(document)

            logger.clear()  # Clear save logs

            repository.find_by_name("Lavande")

            assert logger.count_logs() > 0

    def test_repository_logs_not_found(self):
        """Test that not found results are logged."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            repository.find_by_name("Inexistant")

            assert logger.has_log_containing("non trouvé")

    def test_csv_file_has_correct_name(self):
        """Test that CSV file has the expected name."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            document = DocumentEntity(name="Test")
            repository.save(document)

            csv_path = repository._get_csv_path()
            assert csv_path.endswith("documents.csv")
            assert os.path.basename(csv_path) == "documents.csv"

    def test_multiple_saves_append_to_csv(self):
        """Test that multiple saves append to CSV file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            # Save first document
            ing1 = DocumentEntity(name="First")
            repository.save(ing1)

            # Check file has 1 document + header
            csv_path = repository._get_csv_path()
            with open(csv_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                assert len(lines) == 2  # header + 1 data row

            # Save second document
            ing2 = DocumentEntity(name="Second")
            repository.save(ing2)

            # Check file now has 2 documents + header
            with open(csv_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                assert len(lines) == 3  # header + 2 data rows

    def test_find_by_name_among_multiple_documents(self):
        """Test finding specific document among many."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            # Save multiple documents
            for i in range(10):
                repository.save(DocumentEntity(name=f"Document_{i}"))

            # Save target document
            target = DocumentEntity(name="Target")
            repository.save(target)

            # Save more documents
            for i in range(10, 20):
                repository.save(DocumentEntity(name=f"Document_{i}"))

            # Find target
            found = repository.find_by_name("Target")

            assert found is not None
            assert found.name == "Target"
            assert found.uuid == target.uuid

    def test_find_by_uuid_among_multiple_documents(self):
        """Test finding by UUID among many documents."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            # Save multiple documents
            documents = []
            for i in range(20):
                ing = DocumentEntity(name=f"Document_{i}")
                repository.save(ing)
                documents.append(ing)

            # Find a specific one by UUID
            target = documents[10]
            found = repository.find_by_uuid(target.uuid)

            assert found is not None
            assert found.uuid == target.uuid
            assert found.name == target.name

    def test_repository_preserves_uuid_format(self):
        """Test that UUIDs are correctly preserved through save/load."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            original_uuid = uuid7()
            document = DocumentEntity(name="Test", uuid=original_uuid)
            repository.save(document)

            found = repository.find_by_name("Test")

            assert found.uuid == original_uuid
            assert str(found.uuid) == str(original_uuid)

    def test_integration_create_find_exists_workflow(self):
        """Test realistic workflow with create, find, and exists operations."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TestLogger()
            repository = FilesystemDocumentRepository(logger=logger, output_dir=tmpdir)

            # Initially empty
            assert repository.find_all() == []

            # Create first document
            ing1 = DocumentEntity(name="Gingembre")
            repository.save(ing1)

            # Verify it exists
            assert repository.exists_by_name("Gingembre") is True

            # Find it
            found = repository.find_by_name("Gingembre")
            assert found is not None
            assert found.uuid == ing1.uuid

            # Create second document
            ing2 = DocumentEntity(name="Curcuma")
            repository.save(ing2)

            # List all
            all_ings = repository.find_all()
            assert len(all_ings) == 2

            # Check both exist
            assert repository.exists_by_name("Gingembre") is True
            assert repository.exists_by_name("Curcuma") is True

            # Find by UUID
            found_by_uuid = repository.find_by_uuid(ing2.uuid)
            assert found_by_uuid.name == "Curcuma"

