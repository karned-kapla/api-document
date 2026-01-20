"""
Message routing for the RabbitMQ adapter.

This module defines command routing and message dispatch logic.
"""

from collections.abc import Callable
from typing import Any

from .dtos import RabbitmqResponse
from .handlers import DocumentMessageHandler


class MessageRouter:
    """
    Router for RabbitMQ messages.

    This class handles routing of incoming messages to appropriate handlers.
    """

    def __init__(self, handler: DocumentMessageHandler):
        """
        Initialize the message router.

        Args:
            handler: Message handler instance
        """
        self.handler = handler
        self._routes: dict[str, Callable[[dict[str, Any]], RabbitmqResponse]] = {
            "create": self.handler.handle_create_document,
            "get": self.handler.handle_get_document,
            "list": self.handler.handle_list_documents,
        }

    def route_message(self, command: str, data: dict[str, Any]) -> RabbitmqResponse:
        """
        Route a message to the appropriate handler.

        Args:
            command: Command name
            data: Command data

        Returns:
            Response from handler or error response
        """
        handler = self._routes.get(command)

        if handler is None:
            from adapters.common.response_models import ErrorCode
            return RabbitmqResponse.create_error(
                code = ErrorCode.VALIDATION_ERROR,
                message = "Unknown command",
                detail = f"Unknown command: {command}",
                version = "2.0.0"
            )

        return handler(data)

    def get_available_commands(self) -> list:
        """
        Get list of available commands.

        Returns:
            List of command names
        """
        return list(self._routes.keys())
