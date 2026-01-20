"""
Tests for RabbitMQ Document Adapter.
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, AsyncMock, MagicMock, patch

from adapters.input.RabbitmqDocumentService.rabbitmq_document_adapter import RabbitmqDocumentAdapter
from adapters.input.RabbitmqDocumentService.handlers import DocumentMessageHandler
from adapters.input.RabbitmqDocumentService.config import RabbitmqConfig
from adapters.input.RabbitmqDocumentService.message_router import MessageRouter
from tests.test_helpers import InMemoryDocumentRepository, TestLogger
from core.use_cases.document import DocumentUseCases
from core.use_cases.document_create import CreateDocumentUseCase
from core.use_cases.document_get import GetDocumentUseCase
from core.use_cases.document_list import ListDocumentsUseCase


class TestRabbitmqDocumentAdapter:
    """Test suite for RabbitmqDocumentAdapter."""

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

        self.handler = DocumentMessageHandler(
            logger=self.logger,
            document_service=self.service
        )

        self.config = RabbitmqConfig(
            host="localhost",
            port=5672,
            username="admin",
            password="secret",
            virtual_host="/",
            exchange_name="test.exchange",
            queue_commands="test.commands",
            queue_events="test.events",
            queue_dlq="test.dlq",
            routing_key_commands="test.cmd.#",
            routing_key_events="test.evt.#",
            prefetch_count=1,
            connection_timeout=30,
            heartbeat=60,
            auto_reconnect=True,
            reconnect_delay=5
        )

        self.adapter = RabbitmqDocumentAdapter(
            logger=self.logger,
            config=self.config,
            handler=self.handler
        )

    def teardown_method(self):
        """Cleanup after each test."""
        self.repository.clear()
        self.logger.clear()

    def test_adapter_initialization(self):
        """Test that adapter is properly initialized."""
        assert self.adapter.logger == self.logger
        assert self.adapter.config == self.config
        assert self.adapter.handler == self.handler
        assert isinstance(self.adapter.router, MessageRouter)

    def test_adapter_version(self):
        """Test adapter version constant."""
        assert self.adapter.VERSION == "2.0.0"

    def test_adapter_sets_handler_reference(self):
        """Test that adapter sets reference in handler."""
        assert self.handler.adapter == self.adapter

    def test_adapter_initial_state(self):
        """Test adapter initial state."""
        assert self.adapter.connection is None
        assert self.adapter.channel is None
        assert self.adapter._should_stop is False
        assert self.adapter.exchange is None
        assert self.adapter.dlq is None

    def test_config_get_connection_url(self):
        """Test getting connection URL from config."""
        url = self.config.get_connection_url()

        assert "amqp://" in url
        assert "localhost" in url
        assert "5672" in url


    def test_handler_message_parsing(self):
        """Test that handler can parse message structure."""
        data = {"name": "Tomate"}
        response = self.handler.handle_create_document(data)

        assert response.status == "success"

    def test_router_routes_to_correct_handler(self):
        """Test that router routes messages to correct handler."""
        response = self.adapter.router.route_message("create", {"name": "Tomate"})

        assert response.status == "success"
        assert response.data["name"] == "Tomate"

    def test_adapter_has_router(self):
        """Test that adapter has message router."""
        assert hasattr(self.adapter, 'router')
        assert isinstance(self.adapter.router, MessageRouter)

    def test_router_handler_reference(self):
        """Test that router has handler reference."""
        assert self.adapter.router.handler == self.handler

    def test_config_parameters(self):
        """Test that config parameters are correctly set."""
        assert self.adapter.config.host == "localhost"
        assert self.adapter.config.port == 5672
        assert self.adapter.config.exchange_name == "test.exchange"
        assert self.adapter.config.queue_commands == "test.commands"
        assert self.adapter.config.queue_events == "test.events"

    def test_handler_can_process_create_command(self):
        """Test that handler can process create command."""
        data = {"name": "Carotte"}
        response = self.handler.handle_create_document(data)

        assert response.status == "success"
        assert self.repository.count() == 1

    def test_handler_can_process_list_command(self):
        """Test that handler can process list command."""
        from core.domain.document_entity import DocumentEntity
        self.repository.save(DocumentEntity(name="Tomate"))

        response = self.handler.handle_list_documents({})

        assert response.status == "success"
        assert response.data["count"] == 1

    def test_adapter_logger_is_set(self):
        """Test that adapter logger is properly set."""
        assert self.adapter.logger is not None
        assert self.adapter.logger == self.logger

    def test_should_stop_flag_initial_state(self):
        """Test that _should_stop flag is initially False."""
        assert self.adapter._should_stop is False

    def test_loop_initial_state(self):
        """Test that loop is initially None."""
        assert self.adapter.loop is None

    def test_setup_signal_handlers(self):
        """Test that signal handlers are set up."""
        import signal

        # Store original handlers
        original_sigint = signal.getsignal(signal.SIGINT)
        original_sigterm = signal.getsignal(signal.SIGTERM)

        try:
            self.adapter._setup_signal_handlers()

            # Verify handlers were changed
            assert signal.getsignal(signal.SIGINT) != original_sigint
            assert signal.getsignal(signal.SIGTERM) != original_sigterm
        finally:
            # Restore original handlers
            signal.signal(signal.SIGINT, original_sigint)
            signal.signal(signal.SIGTERM, original_sigterm)

    def test_run_handles_keyboard_interrupt(self):
        """Test that run() handles KeyboardInterrupt."""
        with patch('asyncio.run', side_effect=KeyboardInterrupt()):
            result = self.adapter.run()

            assert result == 0
            assert self.logger.has_log_containing("Interrupted by user")




