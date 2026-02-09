"""Event publisher for NATS JetStream."""

import asyncio
import json
import logging
from typing import Optional

from app.config import settings
from .schemas import CloudEvent

logger = logging.getLogger(__name__)

# NATS client (lazy import to avoid issues when NATS is not available)
_nats_client = None
_jetstream = None


class EventPublisher:
    """Publishes events to NATS JetStream."""

    def __init__(self):
        self._nc = None
        self._js = None
        self._connected = False

    async def connect(self) -> bool:
        """Connect to NATS server."""
        if not settings.NATS_URL:
            logger.info("NATS_URL not configured, event publishing disabled")
            return False

        try:
            import nats

            self._nc = await nats.connect(
                servers=[settings.NATS_URL],
                reconnect_time_wait=2,
                max_reconnect_attempts=10,
                error_cb=self._error_callback,
                disconnected_cb=self._disconnected_callback,
                reconnected_cb=self._reconnected_callback,
            )
            self._js = self._nc.jetstream()
            self._connected = True
            logger.info(f"Connected to NATS at {settings.NATS_URL}")
            return True
        except Exception as e:
            logger.warning(f"Failed to connect to NATS: {e}")
            self._connected = False
            return False

    async def disconnect(self) -> None:
        """Disconnect from NATS server."""
        if self._nc and self._connected:
            await self._nc.drain()
            self._connected = False
            logger.info("Disconnected from NATS")

    async def publish(self, event: CloudEvent) -> bool:
        """Publish an event to NATS JetStream."""
        if not self._connected or not self._js:
            logger.debug(f"NATS not connected, skipping event: {event.type}")
            return False

        try:
            subject = event.to_nats_subject()
            payload = event.model_dump_json().encode()

            ack = await self._js.publish(
                subject,
                payload,
                headers={
                    "Ce-Id": event.id,
                    "Ce-Type": event.type,
                    "Ce-Source": event.source,
                    "Ce-Specversion": event.specversion,
                    "Content-Type": event.datacontenttype,
                },
            )
            logger.debug(
                f"Published event {event.type} to {subject}, "
                f"stream={ack.stream}, seq={ack.seq}"
            )
            return True
        except Exception as e:
            logger.error(f"Failed to publish event {event.type}: {e}")
            return False

    async def publish_many(self, events: list[CloudEvent]) -> int:
        """Publish multiple events, returns count of successful publishes."""
        if not self._connected:
            return 0

        successful = 0
        for event in events:
            if await self.publish(event):
                successful += 1
        return successful

    @property
    def is_connected(self) -> bool:
        """Check if connected to NATS."""
        return self._connected

    async def _error_callback(self, e: Exception) -> None:
        """Handle NATS errors."""
        logger.error(f"NATS error: {e}")

    async def _disconnected_callback(self) -> None:
        """Handle NATS disconnection."""
        logger.warning("Disconnected from NATS")
        self._connected = False

    async def _reconnected_callback(self) -> None:
        """Handle NATS reconnection."""
        logger.info("Reconnected to NATS")
        self._connected = True


# Singleton instance
_publisher: Optional[EventPublisher] = None


async def get_event_publisher() -> EventPublisher:
    """Get or create the event publisher singleton."""
    global _publisher
    if _publisher is None:
        _publisher = EventPublisher()
        await _publisher.connect()
    return _publisher


async def shutdown_publisher() -> None:
    """Shutdown the event publisher."""
    global _publisher
    if _publisher:
        await _publisher.disconnect()
        _publisher = None
