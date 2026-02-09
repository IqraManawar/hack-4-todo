"""Database session and connection management."""

from sqlmodel import SQLModel, Session, create_engine

from app.config import settings

# Create engine - use different settings for SQLite vs PostgreSQL
if settings.DATABASE_URL.startswith("sqlite"):
    # SQLite doesn't support connection pooling settings
    engine = create_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        connect_args={"check_same_thread": False},
    )
else:
    # PostgreSQL with connection pooling for Neon
    engine = create_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
        pool_timeout=30,
        pool_recycle=1800,
    )


def init_db() -> None:
    """Initialize database tables."""
    # Import models to register them with SQLModel
    from app.models import User, Task, Conversation, Message  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_db():
    """Get database session dependency."""
    with Session(engine) as session:
        yield session
