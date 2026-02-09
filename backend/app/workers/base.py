"""Base worker class for NATS JetStream consumers."""

import asyncio
import json
import logging
import signal
from abc import ABC, abstractmethod
from typing import Any, Optional

logger = logging.getLogger(__name__)


class BaseWorker(ABC):
    """Base class for NATS JetStream consumer workers."""

    def __init__(
        self,
        nats_url: str,
        stream: str,
        consumer: str,
        batch_size: int = 10,
        max_retries: int = 3,
    ):
        self.nats_url = nats_url
        self.stream = stream
        self.consumer = consumer
        self.batch_size = batch_size
        self.max_retries = max_retries
        self._nc = None
        self._js = None
        self._sub = None
        self._running = False
        self._shutdown_event = asyncio.Event()

    async def connect(self) -> bool:
        """Connect to NATS and set up subscription."""
        try:
            import nats

            self._nc = await nats.connect(
                servers=[self.nats_url],
                reconnect_time_wait=2,
                max_reconnect_attempts=-1,  # Infinite retries
                error_cb=self._error_callback,
                disconnected_cb=self._disconnected_callback,
                reconnected_cb=self._reconnected_callback,
            )
            self._js = self._nc.jetstream()

            # Create pull subscription
            self._sub = await self._js.pull_subscribe(
                subject="",  # Will be set by the consumer
                durable=self.consumer,
                stream=self.stream,
            )

            logger.info(
                f"Connected to NATS at {self.nats_url}, "
                f"stream={self.stream}, consumer={self.consumer}"
            )
            return True
        except Exception as e:
            logger.error(f"Failed to connect to NATS: {e}")
            return False

    async def disconnect(self) -> None:
        """Disconnect from NATS."""
        if self._sub:
            await self._sub.unsubscribe()
        if self._nc:
            await self._nc.drain()
        logger.info("Disconnected from NATS")

    async def run(self) -> None:
        """Main processing loop."""
        if not await self.connect():
            logger.error("Failed to connect, exiting")
            return

        self._running = True
        logger.info(f"Starting {self.__class__.__name__}")

        # Set up signal handlers
        for sig in (signal.SIGTERM, signal.SIGINT):
            asyncio.get_event_loop().add_signal_handler(
                sig, lambda: asyncio.create_task(self.shutdown())
            )

        while self._running:
            try:
                # Fetch batch of messages
                messages = await self._sub.fetch(
                    batch=self.batch_size,
                    timeout=5,
                )

                for msg in messages:
                    await self._process_message(msg)

            except asyncio.TimeoutError:
                # No messages available, continue polling
                pass
            except Exception as e:
                logger.error(f"Error in processing loop: {e}")
                await asyncio.sleep(1)

        await self.disconnect()
        logger.info(f"{self.__class__.__name__} stopped")

    async def shutdown(self) -> None:
        """Graceful shutdown."""
        logger.info(f"Shutting down {self.__class__.__name__}")
        self._running = False
        self._shutdown_event.set()

    async def _process_message(self, msg) -> None:
        """Process a single message with error handling."""
        try:
            # Parse CloudEvent
            data = json.loads(msg.data.decode())
            event_type = data.get("type", "unknown")
            event_data = data.get("data", {})

            logger.debug(f"Processing event: {event_type}")

            # Call the handler
            await self.handle_event(event_type, event_data, data)

            # Acknowledge the message
            await msg.ack()
            logger.debug(f"Acknowledged event: {event_type}")

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in message: {e}")
            # Negative ack - will be redelivered
            await msg.nak()
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            # Check if we should retry or dead-letter
            metadata = await msg.metadata()
            if metadata.num_delivered >= self.max_retries:
                logger.warning(
                    f"Max retries exceeded, terminating message: {msg.subject}"
                )
                await msg.term()
            else:
                await msg.nak(delay=5)  # Retry after 5 seconds

    @abstractmethod
    async def handle_event(
        self, event_type: str, event_data: dict[str, Any], full_event: dict[str, Any]
    ) -> None:
        """Handle a specific event. Override in subclasses."""
        pass

    async def _error_callback(self, e: Exception) -> None:
        """Handle NATS errors."""
        logger.error(f"NATS error: {e}")

    async def _disconnected_callback(self) -> None:
        """Handle NATS disconnection."""
        logger.warning("Disconnected from NATS")

    async def _reconnected_callback(self) -> None:
        """Handle NATS reconnection."""
        logger.info("Reconnected to NATS")
