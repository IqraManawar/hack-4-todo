"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.session import init_db
from app.api.v1 import auth, tasks, chat
from app.mcp.server import setup_mcp
from app.observability import setup_metrics, setup_logging, setup_tracing
from app.events.publisher import get_event_publisher, shutdown_publisher


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown."""
    # Startup
    # Setup structured logging
    setup_logging(
        level=settings.LOG_LEVEL,
        json_format=not settings.DEBUG
    )

    # Setup distributed tracing
    if settings.JAEGER_ENDPOINT:
        setup_tracing(
            service_name="todo-backend",
            jaeger_endpoint=settings.JAEGER_ENDPOINT
        )

    # Initialize database tables
    init_db()

    # Connect to NATS for event publishing
    await get_event_publisher()

    yield

    # Shutdown
    await shutdown_publisher()


app = FastAPI(
    title="Todo API",
    description="Todo Application REST API with AI Chatbot - Cloud Native",
    version="5.0.0",
    lifespan=lifespan,
)

# Setup Prometheus metrics
setup_metrics(app)

# Configure CORS - filter out duplicates and empty values
origins = list(set(filter(None, [
    settings.FRONTEND_URL,
    "http://localhost:3000" if settings.DEBUG else None,
])))

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Include API routers
app.include_router(auth.router, prefix="/api")
app.include_router(tasks.router, prefix="/api")
app.include_router(chat.router, prefix="/api")

# Mount MCP server
setup_mcp(app)


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Todo API v3.0.0", "docs": "/docs"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
