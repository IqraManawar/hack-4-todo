"""Structured logging configuration for the Todo application."""

import logging
import sys
from pythonjsonlogger import jsonlogger
from datetime import datetime
from typing import Optional


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional fields."""

    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)

        # Add timestamp in ISO format
        log_record["timestamp"] = datetime.utcnow().isoformat() + "Z"

        # Add log level
        log_record["level"] = record.levelname.lower()

        # Add service name
        log_record["service"] = "todo-backend"

        # Add logger name
        log_record["logger"] = record.name

        # Add source location
        if record.pathname:
            log_record["source"] = {
                "file": record.pathname,
                "line": record.lineno,
                "function": record.funcName
            }

        # Move message to correct field
        if "message" not in log_record:
            log_record["message"] = record.getMessage()


def setup_logging(
    level: str = "INFO",
    json_format: bool = True,
    include_trace_id: bool = True
) -> None:
    """
    Setup structured logging for the application.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_format: Whether to use JSON format (for production)
        include_trace_id: Whether to include trace IDs in logs
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper()))

    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, level.upper()))

    if json_format:
        # JSON format for production (Loki-friendly)
        formatter = CustomJsonFormatter(
            fmt="%(timestamp)s %(level)s %(name)s %(message)s",
            json_ensure_ascii=False
        )
    else:
        # Human-readable format for development
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    handler.setFormatter(formatter)
    root_logger.addHandler(handler)

    # Suppress noisy loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


class RequestLogger:
    """Context manager for request logging with correlation ID."""

    def __init__(self, request_id: str, user_id: Optional[str] = None):
        self.request_id = request_id
        self.user_id = user_id
        self.logger = logging.getLogger("request")

    def __enter__(self):
        self.logger.info(
            "Request started",
            extra={
                "request_id": self.request_id,
                "user_id": self.user_id,
                "event": "request_start"
            }
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.logger.error(
                f"Request failed: {exc_val}",
                extra={
                    "request_id": self.request_id,
                    "user_id": self.user_id,
                    "event": "request_error",
                    "error_type": exc_type.__name__ if exc_type else None
                },
                exc_info=True
            )
        else:
            self.logger.info(
                "Request completed",
                extra={
                    "request_id": self.request_id,
                    "user_id": self.user_id,
                    "event": "request_complete"
                }
            )


def get_logger(name: str) -> logging.Logger:
    """Get a named logger."""
    return logging.getLogger(name)
