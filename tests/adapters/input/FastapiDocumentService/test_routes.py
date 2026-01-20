"""
Tests for FastAPI routes.
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from adapters.input.FastapiDocumentService.routes import create_health_router, create_document_router
from adapters.input.FastapiDocumentService.handlers import DocumentRequestHandler
from core.domain.document_entity import DocumentEntity
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestHealthRouter:
    """Test suite for health check router."""

    def setup_method(self):
        """Setup test dependencies."""
        self.app = FastAPI()
        self.app.include_router(create_health_router(version="2.0.0"))
        self.client = TestClient(self.app)

    def test_health_check_endpoint_exists(self):
        """Test that health check endpoint exists."""
        response = self.client.get("/document/v1/health")

        assert response.status_code == 200

    def test_health_check_returns_healthy_status(self):
        """Test that health check returns healthy status."""
        response = self.client.get("/document/v1/health")
        data = response.json()

        assert data["status"] == "healthy"

    def test_health_check_returns_service_name(self):
        """Test that health check returns service name."""
        response = self.client.get("/document/v1/health")
        data = response.json()

        assert data["service"] == "Document Document API"

    def test_health_check_returns_architecture(self):
        """Test that health check returns architecture info."""
        response = self.client.get("/document/v1/health")
        data = response.json()

        assert data["architecture"] == "hexagonal-with-input-port"

    def test_health_check_returns_version(self):
        """Test that health check returns version."""
        response = self.client.get("/document/v1/health")
        data = response.json()

        assert data["version"] == "2.0.0"


class TestDocumentRouter:
    """Test suite for document router."""

    def setup_method(self):
        """Setup test dependencies."""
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

        self.app = FastAPI()
        self.app.include_router(create_document_router(self.handler))
        self.client = TestClient(self.app)

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_create_document_endpoint_success(self):
        """Test creating document via endpoint."""
        response = self.client.post(
            "/document/v1/",
            json={"name": "Tomate"}
        )

        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "success"
        assert data["data"]["name"] == "Tomate"

    def test_create_document_endpoint_returns_uuid(self):
        """Test that create endpoint returns UUID."""
        response = self.client.post(
            "/document/v1/",
            json={"name": "Carotte"}
        )

        data = response.json()
        assert "uuid" in data["data"]
        assert data["data"]["uuid"] is not None

    def test_create_document_endpoint_validation_error(self):
        """Test create with validation error."""
        response = self.client.post(
            "/document/v1/",
            json={"name": ""}
        )

        assert response.status_code == 422

    def test_create_document_endpoint_missing_name(self):
        """Test create without name field."""
        response = self.client.post(
            "/document/v1/",
            json={}
        )

        assert response.status_code == 422

    def test_create_document_endpoint_idempotent(self):
        """Test that creating same document twice is idempotent."""
        response1 = self.client.post(
            "/document/v1/",
            json={"name": "Tomate"}
        )
        response2 = self.client.post(
            "/document/v1/",
            json={"name": "Tomate"}
        )

        data1 = response1.json()
        data2 = response2.json()

        assert data1["data"]["uuid"] == data2["data"]["uuid"]

    def test_get_document_endpoint_found(self):
        """Test getting document via endpoint."""
        self.repository.save(DocumentEntity(name="Tomate"))

        response = self.client.get("/document/v1/Tomate")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["data"]["name"] == "Tomate"

    def test_get_document_endpoint_not_found(self):
        """Test getting non-existent document."""
        response = self.client.get("/document/v1/NonExistent")

        assert response.status_code == 404

    def test_get_document_endpoint_case_insensitive(self):
        """Test that get is case insensitive."""
        self.repository.save(DocumentEntity(name="Tomate"))

        response = self.client.get("/document/v1/tomate")

        assert response.status_code == 200

    def test_list_documents_endpoint_empty(self):
        """Test listing documents when empty."""
        response = self.client.get("/document/v1/")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["data"]["count"] == 0
        assert len(data["data"]["documents"]) == 0

    def test_list_documents_endpoint_with_data(self):
        """Test listing documents with data."""
        self.repository.save(DocumentEntity(name="Tomate"))
        self.repository.save(DocumentEntity(name="Carotte"))

        response = self.client.get("/document/v1/")

        assert response.status_code == 200
        data = response.json()
        assert data["data"]["count"] == 2
        assert len(data["data"]["documents"]) == 2

    def test_list_documents_returns_correct_structure(self):
        """Test that list returns correct data structure."""
        self.repository.save(DocumentEntity(name="Tomate"))

        response = self.client.get("/document/v1/")
        data = response.json()

        assert "status" in data
        assert "data" in data
        assert "meta" in data
        assert "documents" in data["data"]
        assert "count" in data["data"]

    def test_create_document_returns_meta(self):
        """Test that create returns metadata."""
        response = self.client.post(
            "/document/v1/",
            json={"name": "Tomate"}
        )

        data = response.json()
        assert "meta" in data
        assert "timestamp" in data["meta"]
        assert "version" in data["meta"]

    def test_get_document_returns_meta(self):
        """Test that get returns metadata."""
        self.repository.save(DocumentEntity(name="Tomate"))

        response = self.client.get("/document/v1/Tomate")
        data = response.json()

        assert "meta" in data
        assert "timestamp" in data["meta"]
        assert "version" in data["meta"]

    def test_list_documents_returns_meta(self):
        """Test that list returns metadata."""
        response = self.client.get("/document/v1/")
        data = response.json()

        assert "meta" in data
        assert "timestamp" in data["meta"]
        assert "version" in data["meta"]

