from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./reel_factory.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}, # Required for FastAPI with SQLite
    echo=True # Log SQL statements for debugging
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """Dependency provider to get a DB session for a request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables."""
    from models.base import Base
    Base.metadata.create_all(bind=engine)
