"""
Tests for FastAPI DTOs.
"""

import pytest
from pydantic import ValidationError

from adapters.input.FastapiDocumentService.dtos import (
    DocumentCreateRequest,
    DocumentData,
    DocumentResponse,
    DocumentsListData,
    DocumentsListResponse,
    ErrorResponse
)
from core.domain.document_entity import DocumentEntity


class TestDocumentCreateRequest:
    """Test suite for DocumentCreateRequest."""

    def test_create_request_with_valid_name(self):
        """Test creating request with valid name."""
        request = DocumentCreateRequest(name="Tomate")

        assert request.name == "Tomate"

    def test_create_request_validates_min_length(self):
        """Test that request validates minimum name length."""
        with pytest.raises(ValidationError):
            DocumentCreateRequest(name="")

    def test_create_request_validates_max_length(self):
        """Test that request validates maximum name length."""
        long_name = "a" * 201
        with pytest.raises(ValidationError):
            DocumentCreateRequest(name=long_name)

    def test_create_request_accepts_max_valid_length(self):
        """Test that request accepts maximum valid length."""
        valid_name = "a" * 200
        request = DocumentCreateRequest(name=valid_name)

        assert request.name == valid_name

    def test_create_request_is_pydantic_model(self):
        """Test that DocumentCreateRequest is a Pydantic model."""
        request = DocumentCreateRequest(name="Carotte")

        assert hasattr(request, 'model_dump')


class TestDocumentData:
    """Test suite for DocumentData."""

    def test_document_data_creation(self):
        """Test creating document data."""
        data = DocumentData(uuid="123-456", name="Tomate")

        assert data.uuid == "123-456"
        assert data.name == "Tomate"

    def test_document_data_from_entity(self):
        """Test creating document data from entity."""
        entity = DocumentEntity(name="Carotte")

        data = DocumentData.from_entity(entity)

        assert data.uuid == str(entity.uuid)
        assert data.name == "Carotte"

    def test_document_data_is_pydantic_model(self):
        """Test that DocumentData is a Pydantic model."""
        data = DocumentData(uuid="123", name="Oignon")

        assert hasattr(data, 'model_dump')


class TestDocumentResponse:
    """Test suite for DocumentResponse."""

    def test_document_response_creation(self):
        """Test creating document response."""
        from adapters.common.response_models import ResponseMeta

        response = DocumentResponse(
            status="success",
            data=DocumentData(uuid="123", name="Tomate"),
            meta=ResponseMeta(timestamp="2025-12-31T10:00:00Z", version="2.0.0"),
            error=None
        )

        assert response.status == "success"
        assert response.data.name == "Tomate"
        assert response.meta.version == "2.0.0"
        assert response.error is None

    def test_document_response_is_standard_response(self):
        """Test that DocumentResponse inherits from StandardResponse."""
        from adapters.common.response_models import StandardResponse, ResponseMeta

        response = DocumentResponse(
            status="success",
            data=DocumentData(uuid="123", name="Test"),
            meta=ResponseMeta(timestamp="2025-12-31T10:00:00Z", version="2.0.0"),
            error=None
        )

        assert isinstance(response, StandardResponse)


class TestDocumentsListData:
    """Test suite for DocumentsListData."""

    def test_documents_list_data_creation(self):
        """Test creating documents list data."""
        documents = [
            DocumentData(uuid="123", name="Tomate"),
            DocumentData(uuid="456", name="Carotte")
        ]

        data = DocumentsListData(documents=documents, count=2)

        assert len(data.documents) == 2
        assert data.count == 2
        assert data.documents[0].name == "Tomate"
        assert data.documents[1].name == "Carotte"

    def test_documents_list_data_empty(self):
        """Test creating empty documents list data."""
        data = DocumentsListData(documents=[], count=0)

        assert len(data.documents) == 0
        assert data.count == 0

    def test_documents_list_data_is_pydantic_model(self):
        """Test that DocumentsListData is a Pydantic model."""
        data = DocumentsListData(documents=[], count=0)

        assert hasattr(data, 'model_dump')


class TestDocumentsListResponse:
    """Test suite for DocumentsListResponse."""

    def test_documents_list_response_creation(self):
        """Test creating documents list response."""
        from adapters.common.response_models import ResponseMeta

        documents = [DocumentData(uuid="123", name="Tomate")]
        list_data = DocumentsListData(documents=documents, count=1)

        response = DocumentsListResponse(
            status="success",
            data=list_data,
            meta=ResponseMeta(timestamp="2025-12-31T10:00:00Z", version="2.0.0"),
            error=None
        )

        assert response.status == "success"
        assert response.data.count == 1
        assert len(response.data.documents) == 1

    def test_documents_list_response_is_standard_response(self):
        """Test that DocumentsListResponse inherits from StandardResponse."""
        from adapters.common.response_models import StandardResponse, ResponseMeta

        list_data = DocumentsListData(documents=[], count=0)
        response = DocumentsListResponse(
            status="success",
            data=list_data,
            meta=ResponseMeta(timestamp="2025-12-31T10:00:00Z", version="2.0.0"),
            error=None
        )

        assert isinstance(response, StandardResponse)


class TestErrorResponse:
    """Test suite for ErrorResponse."""

    def test_error_response_creation(self):
        """Test creating error response."""
        response = ErrorResponse(
            status="error",
            error={"code": "NOT_FOUND", "message": "Not found"},
            meta={"timestamp": "2025-12-31T10:00:00Z", "version": "2.0.0"}
        )

        assert response.status == "error"
        assert response.error["code"] == "NOT_FOUND"
        assert response.meta["version"] == "2.0.0"

    def test_error_response_is_pydantic_model(self):
        """Test that ErrorResponse is a Pydantic model."""
        response = ErrorResponse(
            status="error",
            error={"code": "ERROR", "message": "Error"},
            meta={"timestamp": "2025-12-31T10:00:00Z", "version": "2.0.0"}
        )

        assert hasattr(response, 'model_dump')

