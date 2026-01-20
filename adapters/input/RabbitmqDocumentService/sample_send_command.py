#!/usr/bin/env python3
"""
Example script to send commands to the document service via RabbitMQ.

Usage:
    python adapters/input/RabbitmqDocumentService/sample_send_command.py create "Tomato"
    python adapters/input/RabbitmqDocumentService/sample_send_command.py get "Tomato"
    python adapters/input/RabbitmqDocumentService/sample_send_command.py list
"""

import asyncio
import json
import os
import sys
import uuid
from datetime import UTC, datetime

from aio_pika import DeliveryMode, ExchangeType, Message, connect_robust


async def send_command(command: str, data: dict):
    """Send a command to the document service."""

    # Connection parameters from environment
    host = os.getenv("RABBITMQ_HOST", "localhost")
    port = int(os.getenv("RABBITMQ_PORT", "6003"))
    username = os.getenv("RABBITMQ_USERNAME", "admin")
    password = os.getenv("RABBITMQ_PASSWORD", "admin")
    exchange = os.getenv("RABBITMQ_EXCHANGE_NAME", "document.exchange")

    # Create connection
    connection = await connect_robust(
        f"amqp://{username}:{password}@{host}:{port}/"
    )

    async with connection:
        channel = await connection.channel()

        # Declare exchange (create if not exists)
        exchange_obj = await channel.declare_exchange(
            exchange,
            ExchangeType.TOPIC,
            durable = True
        )

        # Create a temporary callback queue for RPC
        callback_queue = await channel.declare_queue('', exclusive = True)

        # Generate correlation ID
        correlation_id = str(uuid.uuid4())

        # Prepare message
        routing_key = f"document.cmd.{command}"
        message_data = {
            "command": command,
            "data": data,
            "metadata": {
                "timestamp": datetime.now(UTC).isoformat(),
                "correlation_id": correlation_id
            }
        }

        # Create a future to wait for the response
        response_future: asyncio.Future[bytes] = asyncio.Future()

        async def on_response(message):
            """Handle response message."""
            if message.correlation_id == correlation_id:
                response_future.set_result(message.body)
                await message.ack()

        # Start consuming responses
        await callback_queue.consume(on_response)

        # Send command
        await exchange_obj.publish(
            Message(
                body = json.dumps(message_data).encode(),
                content_type = 'application/json',
                delivery_mode = DeliveryMode.PERSISTENT,
                reply_to = callback_queue.name,
                correlation_id = correlation_id
            ),
            routing_key = routing_key
        )

        print(f"📤 Command sent: {command}")
        print(f"   Routing key: {routing_key}")
        print("   Waiting for response...")

        # Wait for response with timeout
        try:
            response_body = await asyncio.wait_for(response_future, timeout = 10.0)
            response = json.loads(response_body.decode())

            print("\n✅ Response received:")
            print(json.dumps(response, indent = 2))

            # Display data in a more readable format
            if response.get("status") == "success":
                if "data" in response:
                    data = response["data"]
                    if isinstance(data, dict):
                        if "documents" in data:
                            # List response
                            print(f"\n📋 Documents found: {data.get('count', 0)}")
                            for ing in data.get("documents", []):
                                print(f"   • {ing.get('name')} (UUID: {ing.get('uuid')})")
                        else:
                            # Single document response
                            print("\n🥕 Document:")
                            print(f"   UUID: {data.get('uuid')}")
                            print(f"   Name: {data.get('name')}")
            elif response.get("status") == "error":
                error_info = response.get("error", {})
                print(f"\n❌ Error: {error_info.get('message', 'Unknown error')}")
                if error_info.get('detail'):
                    print(f"   Detail: {error_info.get('detail')}")
                if error_info.get('code'):
                    print(f"   Code: {error_info.get('code')}")

        except TimeoutError:
            print("\n⏱️  Timeout: No response received after 10 seconds")
            print("   Make sure the RabbitMQ service is running (python main_rabbitmq.py)")
            sys.exit(1)


def main():
    if len(sys.argv) < 2:
        print("Usage: python sample_send_command.py <command> [args...]")
        print("\nCommands:")
        print("  create <name>    - Create an document")
        print("  get <name>       - Get an document")
        print("  list             - List all documents")
        sys.exit(1)

    command = sys.argv[1]

    if command == "create":
        if len(sys.argv) < 3:
            print("Error: create command requires a name")
            sys.exit(1)
        name = sys.argv[2]
        asyncio.run(send_command("create", {"name": name}))

    elif command == "get":
        if len(sys.argv) < 3:
            print("Error: get command requires a name")
            sys.exit(1)
        name = sys.argv[2]
        asyncio.run(send_command("get", {"name": name}))

    elif command == "list":
        asyncio.run(send_command("list", {}))

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
