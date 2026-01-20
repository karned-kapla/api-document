"""
Tests for FastAPI Document Request Handler.
"""

import pytest
from datetime import datetime
from fastapi import HTTPException

from adapters.input.FastapiDocumentService.handlers import DocumentRequestHandler
from adapters.input.FastapiDocumentService.dtos import (
    DocumentCreateRequest,
    DocumentResponse,
    DocumentsListResponse
)
from adapters.common.response_models import ErrorCode
from core.domain.document_entity import DocumentEntity
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestDocumentRequestHandler:
    """Test suite for DocumentRequestHandler."""

    def setup_method(self):
        """Setup test dependencies for each test."""
        self.repository = InMemoryDocumentRepository()
        self.logger = TestLogger()

        create_usecase = CreateDocumentUseCase(self.repository, self.logger)
        get_usecase = GetDocumentUseCase(self.repository, self.logger)
        list_usecase = ListDocumentsUseCase(self.repository, self.logger)

        self.service = DocumentUseCases(
            create_usecase=create_usecase,
            get_usecase=get_usecase,
            list_usecase=list_usecase,
            logger=self.logger
        )

        self.handler = DocumentRequestHandler(
            document_service=self.service,
            logger=self.logger
        )

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_handler_initialization(self):
        """Test that handler is properly initialized."""
        assert self.handler.logger == self.logger
        assert self.handler.document_service == self.service

    def test_handler_version(self):
        """Test handler version constant."""
        assert self.handler.VERSION == "2.0.0"

    def test_create_meta(self):
        """Test creating response metadata."""
        meta = self.handler._create_meta()

        assert meta.version == "2.0.0"
        assert meta.timestamp is not None

    def test_handle_create_document_success(self):
        """Test successful document creation."""
        request = DocumentCreateRequest(name="Tomate")

        response = self.handler.handle_create_document(request)

        assert response.status == "success"
        assert response.data.name == "Tomate"
        assert response.data.uuid is not None
        assert response.error is None
        assert response.meta.version == "2.0.0"

    def test_handle_create_document_logs_request(self):
        """Test that create document logs request."""
        request = DocumentCreateRequest(name="Carotte")

        self.handler.handle_create_document(request)

        assert self.logger.has_log_containing("POST /documents")

    def test_handle_create_document_logs_success(self):
        """Test that create document logs success."""
        request = DocumentCreateRequest(name="Oignon")

        self.handler.handle_create_document(request)

        assert self.logger.has_log_containing("Document created/retrieved")

    def test_handle_create_document_validation_error(self):
        """Test create document with validation error."""
        # Pydantic validates BEFORE calling the handler, so we test with whitespace
        request = DocumentCreateRequest(name="   ")

        with pytest.raises(HTTPException) as exc_info:
            self.handler.handle_create_document(request)

        assert exc_info.value.status_code == 400
        assert "error" in exc_info.value.detail

    def test_handle_create_document_validation_error_logs(self):
        """Test that validation error is logged."""
        request = DocumentCreateRequest(name="   ")

        try:
            self.handler.handle_create_document(request)
        except HTTPException:
            pass

        assert self.logger.has_log_containing("Validation error")

    def test_handle_create_document_validation_error_response_format(self):
        """Test validation error response format."""
        request = DocumentCreateRequest(name="   ")

        with pytest.raises(HTTPException) as exc_info:
            self.handler.handle_create_document(request)

        error_detail = exc_info.value.detail
        assert error_detail["status"] == "error"
        assert error_detail["error"]["code"] == ErrorCode.VALIDATION_ERROR
        assert "meta" in error_detail

    def test_handle_get_document_found(self):
        """Test getting document that exists."""
        self.repository.save(DocumentEntity(name="Tomate"))

        response = self.handler.handle_get_document("Tomate")

        assert response.status == "success"
        assert response.data.name == "Tomate"
        assert response.error is None

    def test_handle_get_document_logs_request(self):
        """Test that get document logs request."""
        self.repository.save(DocumentEntity(name="Carotte"))

        self.handler.handle_get_document("Carotte")

        assert self.logger.has_log_containing("GET /documents/Carotte")

    def test_handle_get_document_logs_success(self):
        """Test that get document logs success."""
        self.repository.save(DocumentEntity(name="Oignon"))

        self.handler.handle_get_document("Oignon")

        assert self.logger.has_log_containing("Document found")

    def test_handle_get_document_not_found(self):
        """Test getting document that doesn't exist."""
        with pytest.raises(HTTPException) as exc_info:
            self.handler.handle_get_document("NonExistent")

        assert exc_info.value.status_code == 404

    def test_handle_get_document_not_found_logs_warning(self):
        """Test that not found logs warning."""
        try:
            self.handler.handle_get_document("NonExistent")
        except HTTPException:
            pass

        assert self.logger.has_log_containing("Document not found")

    def test_handle_get_document_not_found_response_format(self):
        """Test not found error response format."""
        with pytest.raises(HTTPException) as exc_info:
            self.handler.handle_get_document("Unknown")

        error_detail = exc_info.value.detail
        assert error_detail["status"] == "error"
        assert error_detail["error"]["code"] == ErrorCode.NOT_FOUND
        assert "Unknown" in error_detail["error"]["detail"]

    def test_handle_list_documents_empty(self):
        """Test listing documents when repository is empty."""
        response = self.handler.handle_list_documents()

        assert response.status == "success"
        assert response.data.count == 0
        assert len(response.data.documents) == 0

    def test_handle_list_documents_with_data(self):
        """Test listing documents with data."""
        self.repository.save(DocumentEntity(name="Tomate"))
        self.repository.save(DocumentEntity(name="Carotte"))

        response = self.handler.handle_list_documents()

        assert response.status == "success"
        assert response.data.count == 2
        assert len(response.data.documents) == 2

    def test_handle_list_documents_logs_request(self):
        """Test that list documents logs request."""
        self.handler.handle_list_documents()

        assert self.logger.has_log_containing("GET /documents")

    def test_handle_list_documents_logs_count(self):
        """Test that list documents logs count."""
        self.repository.save(DocumentEntity(name="Tomate"))

        self.handler.handle_list_documents()

        assert self.logger.has_log_containing("1 documents found")

    def test_handle_list_documents_response_format(self):
        """Test list documents response format."""
        self.repository.save(DocumentEntity(name="Tomate"))

        response = self.handler.handle_list_documents()

        assert isinstance(response, DocumentsListResponse)
        assert response.status == "success"
        assert response.error is None
        assert response.meta.version == "2.0.0"

    def test_handle_create_document_idempotent(self):
        """Test that creating same document twice is idempotent."""
        request = DocumentCreateRequest(name="Tomate")

        response1 = self.handler.handle_create_document(request)
        response2 = self.handler.handle_create_document(request)

        assert response1.data.uuid == response2.data.uuid
        assert self.repository.count() == 1



