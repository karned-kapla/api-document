"""Configuration for RabbitMQ Document Service."""

import os
from dataclasses import dataclass


@dataclass
class RabbitmqConfig:
    """RabbitMQ connection and queue configuration."""

    # Connection
    host: str
    port: int
    username: str
    password: str
    virtual_host: str

    # Exchange
    exchange_name: str

    # Queues
    queue_commands: str
    queue_events: str
    queue_dlq: str

    # Routing Keys
    routing_key_commands: str
    routing_key_events: str

    # QoS
    prefetch_count: int

    # Connection options
    connection_timeout: int
    heartbeat: int

    # Reconnection
    auto_reconnect: bool
    reconnect_delay: int

    @classmethod
    def from_env(cls) -> "RabbitmqConfig":
        """Create configuration from environment variables."""
        return cls(
            host = os.getenv("RABBITMQ_HOST", "localhost"),
            port = int(os.getenv("RABBITMQ_PORT", "6003")),
            username = os.getenv("RABBITMQ_USERNAME", os.getenv("RABBITMQ_USER", "admin")),
            password = os.getenv("RABBITMQ_PASSWORD", "admin"),
            virtual_host = os.getenv("RABBITMQ_VHOST", "/"),
            exchange_name = os.getenv("RABBITMQ_EXCHANGE_NAME", "document.exchange"),
            queue_commands = os.getenv("RABBITMQ_QUEUE_COMMANDS", "document.commands.queue"),
            queue_events = os.getenv("RABBITMQ_QUEUE_EVENTS", "document.events.queue"),
            queue_dlq = os.getenv("RABBITMQ_QUEUE_DLQ", "document.dlq"),
            routing_key_commands = os.getenv("RABBITMQ_ROUTING_KEY_COMMANDS", "document.cmd.#"),
            routing_key_events = os.getenv("RABBITMQ_ROUTING_KEY_EVENTS", "document.evt.#"),
            prefetch_count = int(os.getenv("RABBITMQ_PREFETCH_COUNT", "1")),
            connection_timeout = int(os.getenv("RABBITMQ_CONNECTION_TIMEOUT", "30")),
            heartbeat = int(os.getenv("RABBITMQ_HEARTBEAT", "60")),
            auto_reconnect = os.getenv("RABBITMQ_AUTO_RECONNECT", "true").lower() == "true",
            reconnect_delay = int(os.getenv("RABBITMQ_RECONNECT_DELAY", "5")),
        )

    def get_connection_url(self) -> str:
        """Build RabbitMQ connection URL."""
        return f"amqp://{self.username}:{self.password}@{self.host}:{self.port}{self.virtual_host}"

    def get_connection_parameters(self) -> dict:
        """Get connection parameters for pika."""
        return {
            "host": self.host,
            "port": self.port,
            "virtual_host": self.virtual_host,
            "credentials": (self.username, self.password),
            "connection_timeout": self.connection_timeout,
            "heartbeat": self.heartbeat,
        }
