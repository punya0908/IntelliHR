import uuid
from datetime import datetime
from typing import Generator
from sqlalchemy import create_engine, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from app.config import settings

# Create engine
engine = create_engine(settings.database_url)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """
    Base declarative class for SQLAlchemy models.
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
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
