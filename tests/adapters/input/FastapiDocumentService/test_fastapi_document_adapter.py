"""
Tests for FastAPI Document Adapter.
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from adapters.input.FastapiDocumentService.fastapi_document_adapter import FastapiDocumentAdapter
from adapters.input.FastapiDocumentService.handlers import DocumentRequestHandler
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestFastapiDocumentAdapter:
    """Test suite for FastapiDocumentAdapter."""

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

        self.adapter = FastapiDocumentAdapter(
            handler=self.handler,
            logger=self.logger
        )

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_adapter_initialization(self):
        """Test that adapter is properly initialized."""
        assert self.adapter.handler == self.handler
        assert self.adapter.logger == self.logger
        assert isinstance(self.adapter.app, FastAPI)

    def test_adapter_version(self):
        """Test adapter version constant."""
        assert self.adapter.VERSION == "2.0.0"

    def test_adapter_title(self):
        """Test adapter title constant."""
        assert "Document" in self.adapter.TITLE

    def test_adapter_description(self):
        """Test adapter description constant."""
        assert "Hexagonale" in self.adapter.DESCRIPTION

    def test_get_app_returns_fastapi_instance(self):
        """Test that get_app returns FastAPI instance."""
        app = self.adapter.get_app()

        assert isinstance(app, FastAPI)

    def test_app_has_correct_title(self):
        """Test that app has correct title."""
        app = self.adapter.get_app()

        assert app.title == self.adapter.TITLE

    def test_app_has_correct_version(self):
        """Test that app has correct version."""
        app = self.adapter.get_app()

        assert app.version == self.adapter.VERSION

    def test_app_has_correct_description(self):
        """Test that app has correct description."""
        app = self.adapter.get_app()

        assert app.description == self.adapter.DESCRIPTION

    def test_adapter_creates_test_client(self):
        """Test that adapter can create test client."""
        app = self.adapter.get_app()
        client = TestClient(app)

        assert client is not None

    def test_health_endpoint_registered(self):
        """Test that health endpoint is registered."""
        app = self.adapter.get_app()

        with TestClient(app) as client:
            response = client.get("/document/v1/health")
            assert response.status_code == 200

    def test_create_document_endpoint_registered(self):
        """Test that create document endpoint is registered."""
        app = self.adapter.get_app()

        with TestClient(app) as client:
            response = client.post(
                "/document/v1/",
                json={"name": "Tomate"}
            )
            assert response.status_code == 201

    def test_get_document_endpoint_registered(self):
        """Test that get document endpoint is registered."""
        from core.domain.document_entity import DocumentEntity
        self.repository.save(DocumentEntity(name="Tomate"))

        app = self.adapter.get_app()

        with TestClient(app) as client:
            response = client.get("/document/v1/Tomate")
            assert response.status_code == 200

    def test_list_documents_endpoint_registered(self):
        """Test that list documents endpoint is registered."""
        app = self.adapter.get_app()

        with TestClient(app) as client:
            response = client.get("/document/v1/")
            assert response.status_code == 200

    def test_lifespan_logs_startup(self):
        """Test that lifespan logs startup message."""
        app = self.adapter.get_app()

        with TestClient(app):
            assert self.logger.has_log_containing("démarrée")

    def test_lifespan_logs_shutdown(self):
        """Test that lifespan logs shutdown message."""
        app = self.adapter.get_app()

        with TestClient(app):
            pass

        assert self.logger.has_log_containing("Arrêt")

