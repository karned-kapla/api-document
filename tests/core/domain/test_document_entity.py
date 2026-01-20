"""
Tests for DocumentEntity domain entity.
"""

import pytest
from uuid6 import UUID, uuid7

from core.domain.document_entity import DocumentEntity


class TestDocumentEntity:
    """Test suite for DocumentEntity."""

    def test_create_document_with_auto_uuid(self):
        """Test creating an document with automatically generated UUID."""
        document = DocumentEntity(name="Tomate")

        assert document.name == "Tomate"
        assert isinstance(document.uuid, UUID)
        assert document.uuid is not None

    def test_create_document_with_provided_uuid(self):
        """Test creating an document with a provided UUID."""
        custom_uuid = uuid7()
        document = DocumentEntity(name="Carotte", uuid=custom_uuid)

        assert document.name == "Carotte"
        assert document.uuid == custom_uuid

    def test_two_documents_have_different_uuids(self):
        """Test that two documents created separately have different UUIDs."""
        document1 = DocumentEntity(name="Pomme")
        document2 = DocumentEntity(name="Poire")

        assert document1.uuid != document2.uuid

    def test_document_name_can_be_accessed(self):
        """Test that document name is accessible."""
        document = DocumentEntity(name="Oignon")

        assert document.name == "Oignon"

    def test_document_uuid_can_be_accessed(self):
        """Test that document UUID is accessible."""
        document = DocumentEntity(name="Ail")

        assert hasattr(document, "uuid")
        assert isinstance(document.uuid, UUID)

    def test_document_with_empty_name(self):
        """Test creating an document with empty name (allowed at entity level)."""
        # Note: Validation should happen in use cases, not in the entity
        document = DocumentEntity(name="")

        assert document.name == ""
        assert isinstance(document.uuid, UUID)

    def test_document_with_long_name(self):
        """Test creating an document with a very long name."""
        long_name = "A" * 300
        document = DocumentEntity(name=long_name)

        assert document.name == long_name
        assert len(document.name) == 300

    def test_document_equality_by_uuid(self):
        """Test that two documents with the same UUID are considered equal."""
        shared_uuid = uuid7()
        document1 = DocumentEntity(name="Basilic", uuid=shared_uuid)
        document2 = DocumentEntity(name="Basilic", uuid=shared_uuid)

        # Dataclasses with same values are equal
        assert document1 == document2

    def test_document_inequality_by_uuid(self):
        """Test that two documents with different UUIDs are not equal."""
        document1 = DocumentEntity(name="Thym")
        document2 = DocumentEntity(name="Thym")

        # Different UUIDs mean different instances
        assert document1 != document2

    def test_document_name_with_special_characters(self):
        """Test creating an document with special characters in name."""
        document = DocumentEntity(name="Piment d'Espelette")

        assert document.name == "Piment d'Espelette"

    def test_document_name_with_unicode(self):
        """Test creating an document with unicode characters."""
        document = DocumentEntity(name="Café ☕")

        assert document.name == "Café ☕"

    def test_document_is_dataclass(self):
        """Test that DocumentEntity is a dataclass."""
        from dataclasses import is_dataclass

        assert is_dataclass(DocumentEntity)

    def test_document_repr(self):
        """Test the string representation of an document."""
        document = DocumentEntity(name="Persil")
        repr_str = repr(document)

        assert "DocumentEntity" in repr_str
        assert "Persil" in repr_str
        assert str(document.uuid) in repr_str

