from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from models.models import Log
from .base_repository import BaseRepository

class LogRepository(BaseRepository[Log, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> List[Log]:
        return db.query(Log).filter(Log.project_id == project_id).all()

    def get_by_level(self, db: Session, *, level: str) -> List[Log]:
        return db.query(Log).filter(Log.level == level).all()

    def get_by_project_and_level(self, db: Session, *, project_id: UUID, level: str) -> List[Log]:
        return db.query(Log).filter(
            Log.project_id == project_id,
            Log.level == level
        ).all()

log_repo = LogRepository(Log)
