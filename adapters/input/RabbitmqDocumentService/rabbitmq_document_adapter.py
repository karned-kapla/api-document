"""
RabbitMQ adapter for the Document microservice.

This is a primary adapter that exposes the document use cases
through message-based communication using RabbitMQ.
"""

import asyncio
import json
import signal

from aio_pika import DeliveryMode, ExchangeType, Message, connect_robust
from aio_pika.abc import (
    AbstractIncomingMessage,
    AbstractRobustChannel,
    AbstractRobustConnection,
    AbstractRobustExchange,
    AbstractRobustQueue,
)

from core.ports.output.logger import LogLevel

from .config import RabbitmqConfig
from .handlers import DocumentMessageHandler
from .message_router import MessageRouter


class RabbitmqDocumentAdapter:
    """RabbitMQ adapter for document management."""

    VERSION = "2.0.0"

    def __init__(
            self,
            logger,
            config: RabbitmqConfig,
            handler: DocumentMessageHandler,
    ):
        """
        Initialize the RabbitMQ adapter.

        Args:
            container: Dependency injection container with all required services
            config: RabbitMQ configuration (defaults to environment variables)
        """
        self.exchange: AbstractRobustExchange | None = None
        self.dlq: AbstractRobustQueue | None = None
        self.logger = logger
        self.config = config

        # Initialize handler and router
        self.handler = handler
        self.handler.set_adapter(self)  # Set adapter reference for event publishing
        self.router = MessageRouter(self.handler)

        self.connection: AbstractRobustConnection | None = None
        self.channel: AbstractRobustChannel | None = None
        self.commands_queue: AbstractRobustQueue | None = None
        self.events_queue: AbstractRobustQueue | None = None
        self._should_stop = False
        self.loop: asyncio.AbstractEventLoop | None = None

    async def connect(self) -> bool:
        """Establish connection to RabbitMQ."""
        try:
            connection_url = self.config.get_connection_url()
            self.logger.log(LogLevel.INFO, f"🔌 Connecting to RabbitMQ: {self.config.host}:{self.config.port}")

            self.connection = await connect_robust(
                connection_url,
                timeout = self.config.connection_timeout,
                reconnect_interval = self.config.reconnect_delay
            )

            channel = await self.connection.channel()
            self.channel = channel  # type: ignore[assignment]
            await self.channel.set_qos(prefetch_count = self.config.prefetch_count)

            # Declare main exchange (topic)
            self.exchange = await self.channel.declare_exchange(
                self.config.exchange_name,
                ExchangeType.TOPIC,
                durable = True
            )

            self.logger.log(LogLevel.INFO, f"✅ Exchange declared: {self.config.exchange_name}")

            # Declare Dead Letter Queue (DLQ)
            self.dlq = await self.channel.declare_queue(
                self.config.queue_dlq,
                durable = True
            )
            self.logger.log(LogLevel.INFO, f"✅ DLQ declared: {self.config.queue_dlq}")

            # Declare Commands Queue with DLQ
            dlx_args = {
                'x-dead-letter-exchange': '',
                'x-dead-letter-routing-key': self.config.queue_dlq
            }
            self.commands_queue = await self.channel.declare_queue(
                self.config.queue_commands,
                durable = True,
                arguments = dlx_args
            )
            self.logger.log(LogLevel.INFO, f"✅ Commands queue declared: {self.config.queue_commands}")

            # Bind Commands Queue to Exchange
            await self.commands_queue.bind(
                self.exchange,
                routing_key = self.config.routing_key_commands
            )
            self.logger.log(LogLevel.INFO, f"✅ Commands queue bound with: {self.config.routing_key_commands}")

            # Declare Events Queue with DLQ
            self.events_queue = await self.channel.declare_queue(
                self.config.queue_events,
                durable = True,
                arguments = dlx_args
            )
            self.logger.log(LogLevel.INFO, f"✅ Events queue declared: {self.config.queue_events}")

            # Bind Events Queue to Exchange
            await self.events_queue.bind(
                self.exchange,
                routing_key = self.config.routing_key_events
            )
            self.logger.log(LogLevel.INFO, f"✅ Events queue bound with: {self.config.routing_key_events}")

            self.logger.log(LogLevel.INFO, "✅ Connected to RabbitMQ - Listening on commands queue")
            return True

        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ RabbitMQ connection error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
            return False

    async def _handle_message(self, message: AbstractIncomingMessage):
        """
        Handle incoming RabbitMQ message.

        Args:
            message: Incoming message from aio-pika
        """
        async with message.process():
            try:
                # Parse message
                body = json.loads(message.body.decode('utf-8'))
                command = body.get("command")
                data = body.get("data", {})

                self.logger.log(LogLevel.INFO, f"📨 Message received - Command: {command}")

                # Route to appropriate handler via router
                response = self.router.route_message(command, data)

                # Send response if reply_to is specified
                if message.reply_to:
                    await self._send_response(
                        reply_to = message.reply_to,
                        correlation_id = message.correlation_id,
                        response = response.to_dict()
                    )

                self.logger.log(LogLevel.INFO, "✅ Message processed successfully")

            except json.JSONDecodeError as e:
                self.logger.log(LogLevel.ERROR, f"❌ JSON parsing error: {str(e)}")
                # Message will be nacked automatically by context manager
                raise
            except Exception as e:
                self.logger.log(LogLevel.ERROR, f"❌ Processing error: {type(e).__name__}")
                self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")
                # Message will be nacked and requeued automatically
                raise

    async def _send_response(
            self,
            reply_to: str,
            correlation_id: str | None,
            response: dict
    ):
        """
        Send response message.

        Args:
            reply_to: Reply queue name
            correlation_id: Correlation ID for request/response matching
            response: Response data
        """
        try:
            response_body = json.dumps(response).encode('utf-8')
            message = Message(
                body = response_body,
                correlation_id = correlation_id,
                content_type = "application/json"
            )

            await self.channel.default_exchange.publish(
                message,
                routing_key = reply_to
            )
        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Error sending response: {str(e)}")

    async def publish_event(self, event_type: str, event_data: dict):
        """
        Publish an event to the events queue.

        Args:
            event_type: Type of event (e.g., 'document.created', 'document.updated')
            event_data: Event data payload
        """
        if self.channel is None or self.channel.is_closed:
            self.logger.log(LogLevel.ERROR, "❌ Cannot publish event: channel not available")
            return

        try:
            routing_key = f"document.evt.{event_type}"
            event_message = {
                "event": event_type,
                "data": event_data
            }

            event_body = json.dumps(event_message).encode('utf-8')
            message = Message(
                body = event_body,
                content_type = "application/json",
                delivery_mode = DeliveryMode.PERSISTENT
            )

            await self.exchange.publish(
                message,
                routing_key = routing_key
            )
            self.logger.log(LogLevel.INFO, f"📤 Event published: {event_type}")
        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Error publishing event: {str(e)}")

    async def start_consuming(self):
        """Start consuming messages from RabbitMQ commands queue."""
        if self.channel is None:
            self.logger.log(LogLevel.ERROR, "❌ Channel not initialized. Call connect() first.")
            return

        self.logger.log(LogLevel.INFO, f"🎧 Listening on queue: {self.config.queue_commands}")
        self.logger.log(LogLevel.INFO, "   Press Ctrl+C to stop")

        try:
            async with self.commands_queue.iterator() as queue_iter:
                async for message in queue_iter:
                    if self._should_stop:
                        break
                    await self._handle_message(message)

        except KeyboardInterrupt:
            self.logger.log(LogLevel.INFO, "🛑 User interruption")
        except Exception as e:
            self.logger.log(LogLevel.ERROR, f"❌ Consumption error: {type(e).__name__}")
            self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")

    async def stop(self):
        """Stop the adapter and close connections."""
        self.logger.log(LogLevel.INFO, "🛑 Stopping RabbitMQ adapter...")

        self._should_stop = True

        if self.channel and not self.channel.is_closed:
            try:
                await self.channel.close()
            except Exception as e:
                self.logger.log(LogLevel.ERROR, f"❌ Error closing channel: {str(e)}")

        if self.connection and not self.connection.is_closed:
            try:
                await self.connection.close()
            except Exception as e:
                self.logger.log(LogLevel.ERROR, f"❌ Error closing connection: {str(e)}")

        self.logger.log(LogLevel.INFO, "✅ RabbitMQ adapter stopped")

    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""

        def signal_handler(sig, frame):
            self.logger.log(LogLevel.INFO, f"🛑 Signal received ({sig}), graceful shutdown...")
            self._should_stop = True

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    async def run_async(self, auto_reconnect: bool | None = None) -> int:
        """
        Async entry point for the RabbitMQ adapter.

        Args:
            auto_reconnect: Override config auto_reconnect setting

        Returns:
            Exit code (0 for success, non-zero for error)
        """
        if auto_reconnect is None:
            auto_reconnect = self.config.auto_reconnect

        self._setup_signal_handlers()
        self.logger.log(LogLevel.INFO, f"🚀 Starting RabbitMQ service v{self.VERSION}...")

        while not self._should_stop:
            if not await self.connect():
                if not auto_reconnect:
                    return 1

                self.logger.log(LogLevel.WARNING, f"⏳ Retry in {self.config.reconnect_delay} seconds...")
                try:
                    await asyncio.sleep(self.config.reconnect_delay)
                except asyncio.CancelledError:
                    break
                continue

            try:
                await self.start_consuming()
            except Exception as e:
                self.logger.log(LogLevel.ERROR, f"❌ Error: {type(e).__name__}")
                self.logger.log(LogLevel.ERROR, f"   Message: {str(e)}")

            if not auto_reconnect or self._should_stop:
                break

            self.logger.log(LogLevel.WARNING, f"🔄 Reconnecting in {self.config.reconnect_delay} seconds...")
            try:
                await asyncio.sleep(self.config.reconnect_delay)
            except asyncio.CancelledError:
                break

        await self.stop()
        return 0

    def run(self, auto_reconnect: bool | None = None) -> int:
        """
        Main entry point for the RabbitMQ adapter (sync wrapper).

        Args:
            auto_reconnect: Override config auto_reconnect setting

        Returns:
            Exit code (0 for success, non-zero for error)
        """
        try:
            return asyncio.run(self.run_async(auto_reconnect))
        except KeyboardInterrupt:
            self.logger.log(LogLevel.INFO, "🛑 Interrupted by user")
            return 0
