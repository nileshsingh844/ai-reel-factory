from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base

# --- Database Setup ---

DATABASE_URL = "sqlite:///./reels.db"

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} # Required for SQLite with FastAPI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initializes the database and creates tables if they don't exist."""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency provider for getting a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
