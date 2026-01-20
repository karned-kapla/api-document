"""
Tests for RabbitMQ Message Router.
"""

import pytest
from unittest.mock import Mock

from adapters.input.RabbitmqDocumentService.message_router import MessageRouter
from adapters.input.RabbitmqDocumentService.handlers import DocumentMessageHandler
from adapters.common.response_models import DataclassStandardResponse, ErrorCode
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestMessageRouter:
    """Test suite for MessageRouter."""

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

        self.router = MessageRouter(handler=self.handler)

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_router_initialization(self):
        """Test that router is properly initialized."""
        assert self.router.handler == self.handler

    def test_router_has_routes(self):
        """Test that router has routes configured."""
        assert hasattr(self.router, '_routes')
        assert isinstance(self.router._routes, dict)

    def test_router_has_create_route(self):
        """Test that router has create route."""
        assert "create" in self.router._routes

    def test_router_has_get_route(self):
        """Test that router has get route."""
        assert "get" in self.router._routes

    def test_router_has_list_route(self):
        """Test that router has list route."""
        assert "list" in self.router._routes

    def test_route_message_create_success(self):
        """Test routing create message successfully."""
        response = self.router.route_message("create", {"name": "Tomate"})

        assert response.status == "success"
        assert response.data["name"] == "Tomate"

    def test_route_message_get_success(self):
        """Test routing get message successfully."""
        from core.domain.document_entity import DocumentEntity
        self.repository.save(DocumentEntity(name="Carotte"))

        response = self.router.route_message("get", {"name": "Carotte"})

        assert response.status == "success"
        assert response.data["name"] == "Carotte"

    def test_route_message_list_success(self):
        """Test routing list message successfully."""
        response = self.router.route_message("list", {})

        assert response.status == "success"
        assert "documents" in response.data
        assert "count" in response.data

    def test_route_message_unknown_command(self):
        """Test routing unknown command."""
        response = self.router.route_message("unknown", {})

        assert response.status == "error"
        assert "Unknown command" in response.error.message

    def test_route_message_unknown_command_includes_command_name(self):
        """Test that unknown command error includes command name."""
        response = self.router.route_message("invalid-command", {})

        assert "invalid-command" in response.error.detail

    def test_get_available_commands(self):
        """Test getting list of available commands."""
        commands = self.router.get_available_commands()

        assert isinstance(commands, list)
        assert "create" in commands
        assert "get" in commands
        assert "list" in commands

    def test_get_available_commands_returns_all_routes(self):
        """Test that get_available_commands returns all configured routes."""
        commands = self.router.get_available_commands()

        assert len(commands) == 3

    def test_route_message_passes_data_to_handler(self):
        """Test that router passes data to handler correctly."""
        data = {"name": "Tomate"}

        response = self.router.route_message("create", data)

        assert response.status == "success"
        assert self.repository.count() == 1

    def test_route_message_create_with_validation_error(self):
        """Test routing create message with validation error."""
        response = self.router.route_message("create", {"name": ""})

        assert response.status == "error"
        assert response.error.code == ErrorCode.VALIDATION_ERROR

    def test_route_message_get_not_found(self):
        """Test routing get message for non-existent document."""
        response = self.router.route_message("get", {"name": "NonExistent"})

        assert response.status == "error"
        assert response.error.code == ErrorCode.NOT_FOUND

    def test_route_message_handlers_are_callable(self):
        """Test that all route handlers are callable."""
        for command, handler in self.router._routes.items():
            assert callable(handler)

    def test_route_message_none_command(self):
        """Test routing with None command."""
        response = self.router.route_message(None, {})

        assert response.status == "error"

    def test_route_message_empty_command(self):
        """Test routing with empty command."""
        response = self.router.route_message("", {})

        assert response.status == "error"

    def test_route_message_case_sensitive(self):
        """Test that command routing is case sensitive."""
        response = self.router.route_message("CREATE", {"name": "Tomate"})

        assert response.status == "error"
        assert "Unknown command" in response.error.message

