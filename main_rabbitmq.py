#!/usr/bin/env python3
"""
Document Document RabbitMQ Service - Message-based interface for document management.

This is the main entry point for the RabbitMQ service.
"""
import sys

from adapters.common.dependency_container import DependencyContainer
from adapters.input.RabbitmqDocumentService import RabbitmqDocumentAdapter

def main() -> int:
    """Main entry point."""
    container = DependencyContainer()
    container.config.use_colors.from_value(True)
    container.config.include_timestamp.from_value(True)

    rabbitmq_adapter = RabbitmqDocumentAdapter(
        logger=container.console_logger(),
        config=container.rabbitmq_config(),
        )

    return rabbitmq_adapter.run()


if __name__ == "__main__":
    sys.exit(main())
