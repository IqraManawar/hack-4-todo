"""Analytics worker for processing todo events and aggregating metrics."""

import logging
from collections import defaultdict
from datetime import datetime
from typing import Any

from .base import BaseWorker

logger = logging.getLogger(__name__)


class AnalyticsWorker(BaseWorker):
    """Worker that processes todo events and aggregates analytics."""

    def __init__(self, nats_url: str):
        super().__init__(
            nats_url=nats_url,
            stream="todo-events",
            consumer="analytics",
            batch_size=100,  # Process more messages at once
            max_retries=3,
        )
        # In-memory counters (in production, use Redis or a time-series DB)
        self._counters = defaultdict(int)
        self._user_stats = defaultdict(lambda: defaultdict(int))
        self._hourly_stats = defaultdict(lambda: defaultdict(int))

    async def handle_event(
        self, event_type: str, event_data: dict[str, Any], full_event: dict[str, Any]
    ) -> None:
        """Handle todo events and update analytics."""
        handlers = {
            "com.todoapp.todo.created": self._handle_todo_created,
            "com.todoapp.todo.updated": self._handle_todo_updated,
            "com.todoapp.todo.completed": self._handle_todo_completed,
            "com.todoapp.todo.deleted": self._handle_todo_deleted,
            "com.todoapp.user.registered": self._handle_user_registered,
        }

        handler = handlers.get(event_type)
        if handler:
            await handler(event_data, full_event)
        else:
            # Still count unknown events
            self._counters[f"events.unknown.{event_type}"] += 1

    async def _handle_todo_created(
        self, data: dict[str, Any], event: dict[str, Any]
    ) -> None:
        """Track todo creation metrics."""
        user_id = data.get("user_id", "unknown")
        event_time = self._get_event_hour(event)

        self._counters["todos.created.total"] += 1
        self._user_stats[user_id]["todos_created"] += 1
        self._hourly_stats[event_time]["todos_created"] += 1

        logger.debug(
            f"[ANALYTICS] Todo created - total={self._counters['todos.created.total']}"
        )

    async def _handle_todo_updated(
        self, data: dict[str, Any], event: dict[str, Any]
    ) -> None:
        """Track todo update metrics."""
        user_id = data.get("user_id", "unknown")

        self._counters["todos.updated.total"] += 1
        self._user_stats[user_id]["todos_updated"] += 1

    async def _handle_todo_completed(
        self, data: dict[str, Any], event: dict[str, Any]
    ) -> None:
        """Track todo completion metrics."""
        user_id = data.get("user_id", "unknown")
        event_time = self._get_event_hour(event)

        self._counters["todos.completed.total"] += 1
        self._user_stats[user_id]["todos_completed"] += 1
        self._hourly_stats[event_time]["todos_completed"] += 1

        # Calculate completion rate for user
        created = self._user_stats[user_id].get("todos_created", 0)
        completed = self._user_stats[user_id]["todos_completed"]
        if created > 0:
            rate = (completed / created) * 100
            self._user_stats[user_id]["completion_rate"] = rate
            logger.debug(f"[ANALYTICS] User {user_id} completion rate: {rate:.1f}%")

    async def _handle_todo_deleted(
        self, data: dict[str, Any], event: dict[str, Any]
    ) -> None:
        """Track todo deletion metrics."""
        user_id = data.get("user_id", "unknown")

        self._counters["todos.deleted.total"] += 1
        self._user_stats[user_id]["todos_deleted"] += 1

    async def _handle_user_registered(
        self, data: dict[str, Any], event: dict[str, Any]
    ) -> None:
        """Track user registration metrics."""
        event_time = self._get_event_hour(event)

        self._counters["users.registered.total"] += 1
        self._hourly_stats[event_time]["users_registered"] += 1

        logger.info(
            f"[ANALYTICS] New user registered - "
            f"total={self._counters['users.registered.total']}"
        )

    def _get_event_hour(self, event: dict[str, Any]) -> str:
        """Get the hour bucket for the event."""
        time_str = event.get("time", "")
        try:
            dt = datetime.fromisoformat(time_str.replace("Z", "+00:00"))
            return dt.strftime("%Y-%m-%d-%H")
        except (ValueError, AttributeError):
            return datetime.utcnow().strftime("%Y-%m-%d-%H")

    def get_metrics(self) -> dict[str, Any]:
        """Get current metrics (for Prometheus exposition)."""
        return {
            "counters": dict(self._counters),
            "user_count": len(self._user_stats),
            "hourly_buckets": len(self._hourly_stats),
        }


async def main():
    """Run the analytics worker."""
    import os

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    nats_url = os.getenv("NATS_URL", "nats://localhost:4222")
    worker = AnalyticsWorker(nats_url)
    await worker.run()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
