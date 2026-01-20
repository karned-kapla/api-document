"""
Tests for DependencyContainer.
"""

import pytest
from dependency_injector import providers

from adapters.common.dependency_container import DependencyContainer
from adapters.input.CliDocumentService.handlers import DocumentCommandHandler
from adapters.input.FastapiDocumentService.handlers import DocumentRequestHandler
from adapters.input.RabbitmqDocumentService.config import RabbitmqConfig
from adapters.output.ConsoleLogger.console_logger import ConsoleLogger
from core.ports.output.document_repository import DocumentRepository
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestDependencyContainer:
    """Test suite for DependencyContainer."""

    def test_container_creation(self):
        """Test that container can be created."""
        container = DependencyContainer()
        assert container is not None

    def test_console_logger_provider_exists(self):
        """Test that console_logger provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'console_logger')
        assert isinstance(container.console_logger, providers.Provider)

    def test_document_repository_provider_exists(self):
        """Test that document_repository provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'document_repository')
        assert isinstance(container.document_repository, providers.Provider)

    def test_create_document_use_case_provider_exists(self):
        """Test that create_document_use_case provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'create_document_use_case')
        assert isinstance(container.create_document_use_case, providers.Provider)

    def test_get_document_use_case_provider_exists(self):
        """Test that get_document_use_case provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'get_document_use_case')
        assert isinstance(container.get_document_use_case, providers.Provider)

    def test_list_document_use_case_provider_exists(self):
        """Test that list_document_use_case provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'list_document_use_case')
        assert isinstance(container.list_document_use_case, providers.Provider)

    def test_document_usecases_provider_exists(self):
        """Test that document_usecases provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'document_usecases')
        assert isinstance(container.document_usecases, providers.Provider)

    def test_document_command_handler_provider_exists(self):
        """Test that document_command_handler provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'document_command_handler')
        assert isinstance(container.document_command_handler, providers.Provider)

    def test_document_request_handler_provider_exists(self):
        """Test that document_request_handler provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'document_request_handler')
        assert isinstance(container.document_request_handler, providers.Provider)

    def test_rabbitmq_config_provider_exists(self):
        """Test that rabbitmq_config provider is registered."""
        container = DependencyContainer()
        assert hasattr(container, 'rabbitmq_config')
        assert isinstance(container.rabbitmq_config, providers.Provider)

    def test_console_logger_is_singleton(self):
        """Test that console_logger is a Singleton provider."""
        container = DependencyContainer()
        assert isinstance(container.console_logger, providers.Singleton)

    def test_document_repository_is_singleton(self):
        """Test that document_repository is a Singleton provider."""
        container = DependencyContainer()
        assert isinstance(container.document_repository, providers.Singleton)

    def test_document_usecases_is_singleton(self):
        """Test that document_usecases is a Singleton provider."""
        container = DependencyContainer()
        assert isinstance(container.document_usecases, providers.Singleton)

    def test_create_document_use_case_is_factory(self):
        """Test that create_document_use_case is a Factory provider."""
        container = DependencyContainer()
        assert isinstance(container.create_document_use_case, providers.Factory)

    def test_document_command_handler_is_factory(self):
        """Test that document_command_handler is a Factory provider."""
        container = DependencyContainer()
        assert isinstance(container.document_command_handler, providers.Factory)

    def test_container_has_config(self):
        """Test that container has configuration provider."""
        container = DependencyContainer()
        assert hasattr(container, 'config')
        assert isinstance(container.config, providers.Configuration)

    def test_config_can_be_updated(self):
        """Test that container configuration can be updated."""
        container = DependencyContainer()
        container.config.use_colors.from_value(True)
        container.config.include_timestamp.from_value(False)

        assert container.config.use_colors() is True
        assert container.config.include_timestamp() is False

    def test_console_logger_instantiation_with_config(self):
        """Test that console_logger can be instantiated with configuration."""
        container = DependencyContainer()
        container.config.use_colors.from_value(False)
        container.config.include_timestamp.from_value(True)

        logger = container.console_logger()

        assert isinstance(logger, ConsoleLogger)
        assert logger.use_colors is False
        assert logger.include_timestamp is True

    def test_rabbitmq_config_instantiation(self):
        """Test that rabbitmq_config can be instantiated."""
        container = DependencyContainer()
        config = container.rabbitmq_config()

        assert isinstance(config, RabbitmqConfig)
        assert hasattr(config, 'host')
        assert hasattr(config, 'port')
        assert hasattr(config, 'exchange_name')

