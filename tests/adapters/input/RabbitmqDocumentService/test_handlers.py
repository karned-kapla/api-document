"""
Tests for RabbitMQ Message Handlers.
"""

import pytest

from adapters.input.RabbitmqDocumentService.handlers import DocumentMessageHandler
from adapters.common.response_models import ErrorCode
from core.domain.document_entity import DocumentEntity
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestDocumentMessageHandler:
    """Test suite for DocumentMessageHandler."""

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

        self.handler = DocumentMessageHandler(
            logger=self.logger,
            document_service=self.service
        )

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_handler_initialization(self):
        """Test that handler is properly initialized."""
        assert self.handler.logger == self.logger
        assert self.handler.document_service == self.service
        assert self.handler.adapter is None

    def test_handler_version(self):
        """Test handler version constant."""
        assert self.handler.VERSION == "2.0.0"

    def test_set_adapter(self):
        """Test setting adapter reference."""
        mock_adapter = object()
        self.handler.set_adapter(mock_adapter)

        assert self.handler.adapter == mock_adapter

    def test_handle_create_document_success(self):
        """Test successful document creation."""
        data = {"name": "Tomate"}

        response = self.handler.handle_create_document(data)

        assert response.status == "success"
        assert response.data["name"] == "Tomate"
        assert "uuid" in response.data
        assert self.repository.count() == 1

    def test_handle_create_document_missing_name(self):
        """Test create document with missing name."""
        data = {}

        response = self.handler.handle_create_document(data)

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR
        assert "name" in response.error.detail

    def test_handle_create_document_empty_name(self):
        """Test create document with empty name."""
        data = {"name": ""}

        response = self.handler.handle_create_document(data)

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR

    def test_handle_create_document_logs_request(self):
        """Test that create logs request."""
        data = {"name": "Carotte"}

        self.handler.handle_create_document(data)

        assert self.logger.has_log_containing("Creating document")

    def test_handle_create_document_logs_success(self):
        """Test that create logs success."""
        data = {"name": "Oignon"}

        self.handler.handle_create_document(data)

        assert self.logger.has_log_containing("created/retrieved")

    def test_handle_create_document_validation_error_logs(self):
        """Test that validation error is logged."""
        data = {"name": "   "}

        self.handler.handle_create_document(data)

        assert self.logger.has_log_containing("Validation error")

    def test_handle_get_document_found(self):
        """Test getting document that exists."""
        self.repository.save(DocumentEntity(name="Tomate"))
        data = {"name": "Tomate"}

        response = self.handler.handle_get_document(data)

        assert response.status == "success"
        assert response.data["name"] == "Tomate"

    def test_handle_get_document_not_found(self):
        """Test getting document that doesn't exist."""
        data = {"name": "NonExistent"}

        response = self.handler.handle_get_document(data)

        assert response.status == "error"
        assert response.error.code == ErrorCode.NOT_FOUND

    def test_handle_get_document_missing_name(self):
        """Test get document with missing name."""
        data = {}

        response = self.handler.handle_get_document(data)

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR

    def test_handle_get_document_empty_name(self):
        """Test get document with empty name."""
        data = {"name": ""}

        response = self.handler.handle_get_document(data)

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR

    def test_handle_get_document_logs_request(self):
        """Test that get logs request."""
        self.repository.save(DocumentEntity(name="Carotte"))
        data = {"name": "Carotte"}

        self.handler.handle_get_document(data)

        assert self.logger.has_log_containing("Getting document")

    def test_handle_get_document_logs_success(self):
        """Test that get logs success."""
        self.repository.save(DocumentEntity(name="Oignon"))
        data = {"name": "Oignon"}

        self.handler.handle_get_document(data)

        assert self.logger.has_log_containing("Document found")

    def test_handle_get_document_logs_not_found(self):
        """Test that get logs not found warning."""
        data = {"name": "NonExistent"}

        self.handler.handle_get_document(data)

        assert self.logger.has_log_containing("not found")

    def test_handle_list_documents_empty(self):
        """Test listing documents when empty."""
        data = {}

        response = self.handler.handle_list_documents(data)

        assert response.status == "success"
        assert response.data["count"] == 0
        assert len(response.data["documents"]) == 0

    def test_handle_list_documents_with_data(self):
        """Test listing documents with data."""
        self.repository.save(DocumentEntity(name="Tomate"))
        self.repository.save(DocumentEntity(name="Carotte"))
        data = {}

        response = self.handler.handle_list_documents(data)

        assert response.status == "success"
        assert response.data["count"] == 2
        assert len(response.data["documents"]) == 2

    def test_handle_list_documents_logs_request(self):
        """Test that list logs request."""
        data = {}

        self.handler.handle_list_documents(data)

        assert self.logger.has_log_containing("Listing documents")

    def test_handle_list_documents_logs_count(self):
        """Test that list logs count."""
        self.repository.save(DocumentEntity(name="Tomate"))
        data = {}

        self.handler.handle_list_documents(data)

        assert self.logger.has_log_containing("Found 1 document")

    def test_handle_list_documents_returns_correct_structure(self):
        """Test that list returns correct structure."""
        self.repository.save(DocumentEntity(name="Tomate"))
        data = {}

        response = self.handler.handle_list_documents(data)

        assert "documents" in response.data
        assert "count" in response.data
        assert isinstance(response.data["documents"], list)

    def test_handle_list_documents_includes_uuid_and_name(self):
        """Test that list includes uuid and name for each document."""
        self.repository.save(DocumentEntity(name="Tomate"))
        data = {}

        response = self.handler.handle_list_documents(data)

        document = response.data["documents"][0]
        assert "uuid" in document
        assert "name" in document
        assert document["name"] == "Tomate"

    def test_handle_create_document_idempotent(self):
        """Test that creating same document twice is idempotent."""
        data = {"name": "Tomate"}

        response1 = self.handler.handle_create_document(data)
        response2 = self.handler.handle_create_document(data)

        assert response1.data["uuid"] == response2.data["uuid"]
        assert self.repository.count() == 1

    def test_response_includes_meta_version(self):
        """Test that responses include version in metadata."""
        data = {"name": "Tomate"}

        response = self.handler.handle_create_document(data)

        assert response.meta.version == "2.0.0"




