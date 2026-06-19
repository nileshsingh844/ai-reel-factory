from enum import Enum
import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON
from sqlalchemy.orm import sessionmaker, declarative_base
from typing import Dict, Any

# --- State Enum Definition ---
class State(str, Enum):
    """Enumeration of all possible states in the reel creation workflow."""
    CREATED = "CREATED"
    SCRIPT_READY = "SCRIPT_READY"
    KEYWORDS_READY = "KEYWORDS_READY"
    VIDEOS_READY = "VIDEOS_READY"
    VOICE_READY = "VOICE_READY"
    CAPTIONS_READY = "CAPTIONS_READY"
    TIMELINE_READY = "TIMELINE_READY"
    RENDERING = "RENDERING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

# --- Database Model Definition ---
Base = declarative_base()

class ReelProject(Base):
    """
    SQLAlchemy model representing the state and data of a single reel project.
    """
    __tablename__ = "reel_projects"

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    topic = Column(String, nullable=False)
    state = Column(String, nullable=False, default=State.CREATED.value)
    
    # Payload to store arbitrary JSON data associated with the project
    payload = Column(JSON, default={})

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    
    # History to track every state transition
    history = Column(JSON, default=[])

    def __repr__(self):
        return f"<ReelProject(id={self.id}, uuid='{self.uuid}', state='{self.state}')>"
