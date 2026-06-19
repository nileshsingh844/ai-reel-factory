from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional, List

from models.models import Script
from .base_repository import BaseRepository

class ScriptRepository(BaseRepository[Script, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> Optional[Script]:
        return db.query(Script).filter(Script.project_id == project_id).first()

script_repo = ScriptRepository(Script)
