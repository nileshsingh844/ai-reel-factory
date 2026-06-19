from uuid import UUID as PyUUID
import uuid
from sqlalchemy import String, Text, JSON, ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional

from .base import BaseModel, ProjectBaseModel

# --- Core Project Table ---

class Project(BaseModel):
    """Represents the central project entity."""
    __tablename__ = "projects"
    uuid: Mapped[PyUUID] = mapped_column(Uuid(native_uuid=False), default=uuid.uuid4, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255))
    topic: Mapped[str] = mapped_column(String(500))
    style: Mapped[str] = mapped_column(String(100), default="Informative")
    duration_seconds: Mapped[int] = mapped_column(default=30)
    voice: Mapped[str] = mapped_column(String(100), default="en-US-AriaNeural")
    status: Mapped[str] = mapped_column(String(50), default="CREATED", index=True)
    current_step: Mapped[str] = mapped_column(String(100), default="CREATED")
    completion_percentage: Mapped[int] = mapped_column(default=0)
    output_path: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    
    # Relationships
    scripts: Mapped[List["Script"]] = relationship(back_populates="project")
    keywords: Mapped[List["Keyword"]] = relationship(back_populates="project")
    jobs: Mapped[List["Job"]] = relationship(back_populates="project")

# --- Asset & Data Tables ---

class Script(ProjectBaseModel):
    __tablename__ = "scripts"
    content: Mapped[str] = mapped_column(Text)
    prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    raw_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    generation_metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)  # Provider, model, execution_time, token_usage
    project: Mapped["Project"] = relationship(back_populates="scripts")

class Keyword(ProjectBaseModel):
    __tablename__ = "keywords"
    keyword: Mapped[str] = mapped_column(String(255), index=True)
    project: Mapped["Project"] = relationship(back_populates="keywords")

class VideoAsset(ProjectBaseModel):
    __tablename__ = "video_assets"
    source_url: Mapped[str] = mapped_column(String)
    storage_path: Mapped[str] = mapped_column(String)
    
class AudioAsset(ProjectBaseModel):
    __tablename__ = "audio_assets"
    source_text: Mapped[Optional[str]] = mapped_column(Text)
    storage_path: Mapped[str] = mapped_column(String)

class CaptionAsset(ProjectBaseModel):
    __tablename__ = "caption_assets"
    storage_path: Mapped[str] = mapped_column(String) # Path to SRT/VTT file

class TimelineAsset(ProjectBaseModel):
    __tablename__ = "timeline_assets"
    timeline_data: Mapped[dict] = mapped_column(JSON) # JSON representation of the timeline

# --- Operational Tables ---

class Job(ProjectBaseModel):
    __tablename__ = "jobs"
    status: Mapped[str] = mapped_column(String(50), default="pending", index=True) # e.g., pending, processing, failed, complete
    task_name: Mapped[str] = mapped_column(String(100)) # e.g., "generate_script", "render_video"
    project: Mapped["Project"] = relationship(back_populates="jobs")

class RenderOutput(ProjectBaseModel):
    __tablename__ = "render_outputs"
    output_path: Mapped[str] = mapped_column(String)
    
class Log(ProjectBaseModel):
    __tablename__ = "logs"
    level: Mapped[str] = mapped_column(String(50))
    message: Mapped[str] = mapped_column(Text)
    context: Mapped[Optional[dict]] = mapped_column(JSON)
