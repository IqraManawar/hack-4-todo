"""Notification worker for processing todo events and sending notifications."""

import logging
from typing import Any

from .base import BaseWorker

logger = logging.getLogger(__name__)


class NotificationWorker(BaseWorker):
    """Worker that processes todo events and sends notifications."""

    def __init__(self, nats_url: str):
        super().__init__(
            nats_url=nats_url,
            stream="todo-events",
            consumer="notifications",
            batch_size=10,
            max_retries=5,
        )

    async def handle_event(
        self, event_type: str, event_data: dict[str, Any], full_event: dict[str, Any]
    ) -> None:
        """Handle todo events and send appropriate notifications."""
        handlers = {
            "com.todoapp.todo.created": self._handle_todo_created,
            "com.todoapp.todo.completed": self._handle_todo_completed,
            "com.todoapp.todo.overdue": self._handle_todo_overdue,
        }

        handler = handlers.get(event_type)
        if handler:
            await handler(event_data)
        else:
            logger.debug(f"No notification handler for event type: {event_type}")

    async def _handle_todo_created(self, data: dict[str, Any]) -> None:
        """Handle new todo creation notification."""
        user_id = data.get("user_id")
        title = data.get("title")

        logger.info(f"[NOTIFICATION] New todo created for user {user_id}: {title}")

        # In production, this would:
        # - Send push notification
        # - Send email if enabled
        # - Update websocket subscribers
        await self._send_notification(
            user_id=user_id,
            title="New Todo Created",
            message=f"You created a new todo: {title}",
            notification_type="todo_created",
        )

    async def _handle_todo_completed(self, data: dict[str, Any]) -> None:
        """Handle todo completion notification."""
        user_id = data.get("user_id")
        title = data.get("title")

        logger.info(f"[NOTIFICATION] Todo completed for user {user_id}: {title}")

        await self._send_notification(
            user_id=user_id,
            title="Todo Completed",
            message=f"Congratulations! You completed: {title}",
            notification_type="todo_completed",
        )

    async def _handle_todo_overdue(self, data: dict[str, Any]) -> None:
        """Handle overdue todo notification."""
        user_id = data.get("user_id")
        title = data.get("title")
        due_date = data.get("due_date")

        logger.warning(f"[NOTIFICATION] Todo overdue for user {user_id}: {title}")

        await self._send_notification(
            user_id=user_id,
            title="Todo Overdue",
            message=f"Your todo '{title}' was due on {due_date}",
            notification_type="todo_overdue",
            priority="high",
        )

    async def _send_notification(
        self,
        user_id: str,
        title: str,
        message: str,
        notification_type: str,
        priority: str = "normal",
    ) -> None:
        """Send notification through configured channels."""
        # This is a placeholder - in production, implement actual notification sending:
        # - WebSocket for real-time UI updates
        # - Push notifications (Firebase, APNs)
        # - Email notifications (SendGrid, SES)
        # - Slack/Discord webhooks
        logger.info(
            f"[SEND] Notification to {user_id}: "
            f"type={notification_type}, priority={priority}, "
            f"title={title}"
        )


async def main():
    """Run the notification worker."""
    import os

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    nats_url = os.getenv("NATS_URL", "nats://localhost:4222")
    worker = NotificationWorker(nats_url)
    await worker.run()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
