from datetime import datetime
from uuid import UUID as PyUUID
import uuid
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Uuid
from sqlalchemy.orm import declarative_base, Mapped, mapped_column

Base = declarative_base()

class BaseModel(Base):
    """
    Base model that includes common columns for all tables.
    """
    __abstract__ = True  # This ensures this model doesn't get created in the DB

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ProjectBaseModel(BaseModel):
    """
    Base model for tables that have a direct relationship to a project.
    """
    __abstract__ = True

    project_id: Mapped[PyUUID] = mapped_column(Uuid(native_uuid=False), ForeignKey("projects.uuid"), nullable=False, index=True)
