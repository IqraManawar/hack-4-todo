"""Prometheus metrics for the Todo application."""

from prometheus_client import Counter, Histogram, Gauge, Info, generate_latest, CONTENT_TYPE_LATEST
from fastapi import APIRouter, Response
from functools import wraps
import time

# Application info
app_info = Info("todo_app", "Todo Application information")
app_info.info({
    "version": "5.0.0",
    "phase": "cloud-native"
})

# HTTP Request metrics
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status_code"]
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0]
)

http_requests_in_progress = Gauge(
    "http_requests_in_progress",
    "Number of HTTP requests in progress",
    ["method", "endpoint"]
)

# Business metrics
todos_created_total = Counter(
    "todos_created_total",
    "Total number of todos created",
    ["user_id"]
)

todos_completed_total = Counter(
    "todos_completed_total",
    "Total number of todos completed",
    ["user_id"]
)

todos_deleted_total = Counter(
    "todos_deleted_total",
    "Total number of todos deleted",
    ["user_id"]
)

active_todos_count = Gauge(
    "active_todos_count",
    "Current number of active (incomplete) todos",
    ["user_id"]
)

# Authentication metrics
auth_attempts_total = Counter(
    "auth_attempts_total",
    "Total authentication attempts",
    ["type", "status"]  # type: login/signup, status: success/failure
)

active_sessions = Gauge(
    "active_sessions",
    "Number of active user sessions"
)

# Chat/AI metrics
chat_requests_total = Counter(
    "chat_requests_total",
    "Total chat requests",
    ["status"]
)

chat_request_duration_seconds = Histogram(
    "chat_request_duration_seconds",
    "Chat request duration in seconds",
    buckets=[0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 30.0]
)

openai_tokens_used = Counter(
    "openai_tokens_used",
    "Total OpenAI tokens used",
    ["type"]  # prompt/completion
)

# Database metrics
db_query_duration_seconds = Histogram(
    "db_query_duration_seconds",
    "Database query duration in seconds",
    ["operation"],  # select/insert/update/delete
    buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5]
)

db_connections_active = Gauge(
    "db_connections_active",
    "Number of active database connections"
)

# Event metrics
events_published_total = Counter(
    "events_published_total",
    "Total events published to NATS",
    ["event_type", "status"]
)

events_consumed_total = Counter(
    "events_consumed_total",
    "Total events consumed from NATS",
    ["event_type", "consumer", "status"]
)

event_processing_duration_seconds = Histogram(
    "event_processing_duration_seconds",
    "Event processing duration in seconds",
    ["event_type", "consumer"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5]
)


class Metrics:
    """Container for all metrics with helper methods."""

    # HTTP
    http_requests_total = http_requests_total
    http_request_duration_seconds = http_request_duration_seconds
    http_requests_in_progress = http_requests_in_progress

    # Business
    todos_created_total = todos_created_total
    todos_completed_total = todos_completed_total
    todos_deleted_total = todos_deleted_total
    active_todos_count = active_todos_count

    # Auth
    auth_attempts_total = auth_attempts_total
    active_sessions = active_sessions

    # Chat
    chat_requests_total = chat_requests_total
    chat_request_duration_seconds = chat_request_duration_seconds
    openai_tokens_used = openai_tokens_used

    # Database
    db_query_duration_seconds = db_query_duration_seconds
    db_connections_active = db_connections_active

    # Events
    events_published_total = events_published_total
    events_consumed_total = events_consumed_total
    event_processing_duration_seconds = event_processing_duration_seconds


_metrics = Metrics()


def get_metrics() -> Metrics:
    """Get the metrics singleton."""
    return _metrics


# Metrics router
metrics_router = APIRouter(tags=["observability"])


@metrics_router.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


def setup_metrics(app):
    """Setup metrics collection for the FastAPI app."""
    from starlette.middleware.base import BaseHTTPMiddleware
    from starlette.requests import Request

    class MetricsMiddleware(BaseHTTPMiddleware):
        async def dispatch(self, request: Request, call_next):
            method = request.method
            path = request.url.path

            # Skip metrics endpoint itself
            if path == "/metrics":
                return await call_next(request)

            # Normalize path for metrics (replace IDs with placeholder)
            normalized_path = normalize_path(path)

            http_requests_in_progress.labels(method=method, endpoint=normalized_path).inc()

            start_time = time.time()
            try:
                response = await call_next(request)
                status_code = response.status_code
            except Exception as e:
                status_code = 500
                raise
            finally:
                duration = time.time() - start_time
                http_requests_in_progress.labels(method=method, endpoint=normalized_path).dec()
                http_requests_total.labels(
                    method=method,
                    endpoint=normalized_path,
                    status_code=str(status_code)
                ).inc()
                http_request_duration_seconds.labels(
                    method=method,
                    endpoint=normalized_path
                ).observe(duration)

            return response

    app.add_middleware(MetricsMiddleware)
    app.include_router(metrics_router)


def normalize_path(path: str) -> str:
    """Normalize path by replacing UUIDs and IDs with placeholders."""
    import re

    # Replace UUIDs
    path = re.sub(
        r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',
        '{id}',
        path,
        flags=re.IGNORECASE
    )

    # Replace numeric IDs
    path = re.sub(r'/\d+', '/{id}', path)

    return path


def track_db_query(operation: str):
    """Decorator to track database query duration."""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                return await func(*args, **kwargs)
            finally:
                duration = time.time() - start_time
                db_query_duration_seconds.labels(operation=operation).observe(duration)

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                return func(*args, **kwargs)
            finally:
                duration = time.time() - start_time
                db_query_duration_seconds.labels(operation=operation).observe(duration)

        if asyncio_iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    return decorator


def asyncio_iscoroutinefunction(func):
    """Check if function is a coroutine."""
    import asyncio
    return asyncio.iscoroutinefunction(func)
