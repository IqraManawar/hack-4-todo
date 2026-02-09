"""Distributed tracing configuration using OpenTelemetry."""

import logging
from typing import Optional

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

logger = logging.getLogger(__name__)

# Global tracer
_tracer: Optional[trace.Tracer] = None


def setup_tracing(
    service_name: str = "todo-backend",
    jaeger_endpoint: Optional[str] = None,
    sampling_rate: float = 1.0
) -> trace.Tracer:
    """
    Setup distributed tracing with OpenTelemetry.

    Args:
        service_name: Name of the service for traces
        jaeger_endpoint: Jaeger collector endpoint (e.g., http://jaeger:14268/api/traces)
        sampling_rate: Percentage of traces to sample (0.0 to 1.0)

    Returns:
        Configured tracer instance
    """
    global _tracer

    # Create resource with service info
    resource = Resource.create({
        SERVICE_NAME: service_name,
        "service.version": "5.0.0",
        "deployment.environment": "production"
    })

    # Create tracer provider
    provider = TracerProvider(resource=resource)

    # Add Jaeger exporter if endpoint provided
    if jaeger_endpoint:
        try:
            from opentelemetry.exporter.jaeger.thrift import JaegerExporter

            jaeger_exporter = JaegerExporter(
                collector_endpoint=jaeger_endpoint,
            )
            provider.add_span_processor(BatchSpanProcessor(jaeger_exporter))
            logger.info(f"Jaeger tracing enabled: {jaeger_endpoint}")
        except Exception as e:
            logger.warning(f"Failed to setup Jaeger exporter: {e}")

    # Set as global tracer provider
    trace.set_tracer_provider(provider)

    # Get tracer
    _tracer = trace.get_tracer(service_name)

    return _tracer


def get_tracer() -> trace.Tracer:
    """Get the configured tracer."""
    global _tracer
    if _tracer is None:
        _tracer = trace.get_tracer("todo-backend")
    return _tracer


def setup_fastapi_tracing(app):
    """Setup automatic tracing for FastAPI routes."""
    try:
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

        FastAPIInstrumentor.instrument_app(app)
        logger.info("FastAPI tracing instrumentation enabled")
    except Exception as e:
        logger.warning(f"Failed to setup FastAPI instrumentation: {e}")


class SpanContext:
    """Context manager for creating trace spans."""

    def __init__(self, name: str, attributes: Optional[dict] = None):
        self.name = name
        self.attributes = attributes or {}
        self.span = None

    def __enter__(self):
        tracer = get_tracer()
        self.span = tracer.start_span(self.name)

        for key, value in self.attributes.items():
            self.span.set_attribute(key, value)

        return self.span

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.span:
            if exc_type:
                self.span.set_attribute("error", True)
                self.span.set_attribute("error.type", exc_type.__name__)
                self.span.set_attribute("error.message", str(exc_val))
            self.span.end()


def trace_function(name: Optional[str] = None):
    """Decorator to trace a function."""
    def decorator(func):
        span_name = name or func.__name__

        async def async_wrapper(*args, **kwargs):
            with SpanContext(span_name):
                return await func(*args, **kwargs)

        def sync_wrapper(*args, **kwargs):
            with SpanContext(span_name):
                return func(*args, **kwargs)

        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


def get_current_trace_id() -> Optional[str]:
    """Get current trace ID for correlation."""
    span = trace.get_current_span()
    if span:
        context = span.get_span_context()
        if context.is_valid:
            return format(context.trace_id, '032x')
    return None


def get_current_span_id() -> Optional[str]:
    """Get current span ID."""
    span = trace.get_current_span()
    if span:
        context = span.get_span_context()
        if context.is_valid:
            return format(context.span_id, '016x')
    return None
