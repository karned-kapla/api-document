"""
Tests for RabbitMQ Configuration.
"""

import pytest
import os
from unittest.mock import patch

from adapters.input.RabbitmqDocumentService.config import RabbitmqConfig


class TestRabbitmqConfig:
    """Test suite for RabbitmqConfig."""

    def test_config_creation_with_explicit_values(self):
        """Test creating config with explicit values."""
        config = RabbitmqConfig(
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
            prefetch_count=10,
            connection_timeout=30,
            heartbeat=60,
            auto_reconnect=True,
            reconnect_delay=5
        )

        assert config.host == "localhost"
        assert config.port == 5672
        assert config.username == "admin"
        assert config.password == "secret"
        assert config.virtual_host == "/"
        assert config.exchange_name == "test.exchange"

    def test_config_from_env_with_defaults(self):
        """Test creating config from environment with defaults."""
        with patch.dict(os.environ, {}, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.host == "localhost"
            assert config.port == 6003
            assert config.username == "admin"
            assert config.password == "admin"
            assert config.virtual_host == "/"

    def test_config_from_env_with_custom_values(self):
        """Test creating config from environment with custom values."""
        env_vars = {
            "RABBITMQ_HOST": "custom-host",
            "RABBITMQ_PORT": "5673",
            "RABBITMQ_USERNAME": "custom-user",
            "RABBITMQ_PASSWORD": "custom-pass",
            "RABBITMQ_VHOST": "/custom",
            "RABBITMQ_EXCHANGE_NAME": "custom.exchange",
            "RABBITMQ_QUEUE_COMMANDS": "custom.commands",
            "RABBITMQ_QUEUE_EVENTS": "custom.events",
            "RABBITMQ_QUEUE_DLQ": "custom.dlq",
            "RABBITMQ_ROUTING_KEY_COMMANDS": "custom.cmd.#",
            "RABBITMQ_ROUTING_KEY_EVENTS": "custom.evt.#",
            "RABBITMQ_PREFETCH_COUNT": "5",
            "RABBITMQ_CONNECTION_TIMEOUT": "60",
            "RABBITMQ_HEARTBEAT": "120",
            "RABBITMQ_AUTO_RECONNECT": "false",
            "RABBITMQ_RECONNECT_DELAY": "10"
        }

        with patch.dict(os.environ, env_vars, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.host == "custom-host"
            assert config.port == 5673
            assert config.username == "custom-user"
            assert config.password == "custom-pass"
            assert config.virtual_host == "/custom"
            assert config.exchange_name == "custom.exchange"
            assert config.queue_commands == "custom.commands"
            assert config.queue_events == "custom.events"
            assert config.queue_dlq == "custom.dlq"
            assert config.routing_key_commands == "custom.cmd.#"
            assert config.routing_key_events == "custom.evt.#"
            assert config.prefetch_count == 5
            assert config.connection_timeout == 60
            assert config.heartbeat == 120
            assert config.auto_reconnect is False
            assert config.reconnect_delay == 10

    def test_get_connection_url(self):
        """Test getting connection URL."""
        config = RabbitmqConfig(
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

        url = config.get_connection_url()

        assert url == "amqp://admin:secret@localhost:5672/"

    def test_get_connection_url_with_custom_vhost(self):
        """Test getting connection URL with custom virtual host."""
        config = RabbitmqConfig(
            host="localhost",
            port=5672,
            username="user",
            password="pass",
            virtual_host="/custom",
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

        url = config.get_connection_url()

        assert url == "amqp://user:pass@localhost:5672/custom"

    def test_get_connection_parameters(self):
        """Test getting connection parameters."""
        config = RabbitmqConfig(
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

        params = config.get_connection_parameters()

        assert params["host"] == "localhost"
        assert params["port"] == 5672
        assert params["virtual_host"] == "/"
        assert params["credentials"] == ("admin", "secret")
        assert params["connection_timeout"] == 30
        assert params["heartbeat"] == 60

    def test_config_is_dataclass(self):
        """Test that RabbitmqConfig is a dataclass."""
        config = RabbitmqConfig.from_env()

        assert hasattr(config, '__dataclass_fields__')

    def test_default_exchange_name(self):
        """Test default exchange name."""
        with patch.dict(os.environ, {}, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.exchange_name == "document.exchange"

    def test_default_queue_names(self):
        """Test default queue names."""
        with patch.dict(os.environ, {}, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.queue_commands == "document.commands.queue"
            assert config.queue_events == "document.events.queue"
            assert config.queue_dlq == "document.dlq"

    def test_default_routing_keys(self):
        """Test default routing keys."""
        with patch.dict(os.environ, {}, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.routing_key_commands == "document.cmd.#"
            assert config.routing_key_events == "document.evt.#"

    def test_default_qos_settings(self):
        """Test default QoS settings."""
        with patch.dict(os.environ, {}, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.prefetch_count == 1

    def test_default_connection_settings(self):
        """Test default connection settings."""
        with patch.dict(os.environ, {}, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.connection_timeout == 30
            assert config.heartbeat == 60
            assert config.auto_reconnect is True
            assert config.reconnect_delay == 5

    def test_username_fallback_to_rabbitmq_user(self):
        """Test username falls back to RABBITMQ_USER env var."""
        with patch.dict(os.environ, {"RABBITMQ_USER": "fallback-user"}, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.username == "fallback-user"

    def test_username_prefers_rabbitmq_username(self):
        """Test username prefers RABBITMQ_USERNAME over RABBITMQ_USER."""
        env_vars = {
            "RABBITMQ_USERNAME": "primary-user",
            "RABBITMQ_USER": "fallback-user"
        }
        with patch.dict(os.environ, env_vars, clear=True):
            config = RabbitmqConfig.from_env()

            assert config.username == "primary-user"

