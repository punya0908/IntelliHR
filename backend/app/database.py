import uuid
from datetime import datetime
from typing import Generator
from sqlalchemy import create_engine, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from app.config import settings

# Create engine with connection pooling settings suitable for enterprise scaling
engine = create_engine(
    settings.database_url,
    pool_size=20,          # Standard pool size
    max_overflow=10,       # Allow overflow up to 10 additional connections
    pool_timeout=30,       # Timeout for getting connection from pool
    pool_recycle=1800,     # Recycle connections after 30 minutes to prevent stale links
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """
    Base declarative class for SQLAlchemy models.
    Uses SQLAlchemy 2.0 style type annotations.
    """
    pass


class TimeStampedUUIDModel(Base):
    """
    Abstract base model that implements UUID primary keys and standard timestamps.
    Modules can inherit from this to enforce consistency.
    """
    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )


def get_db() -> Generator:
    """
    Dependency generator to yield database sessions per request.
    Ensures sessions are closed after the request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
