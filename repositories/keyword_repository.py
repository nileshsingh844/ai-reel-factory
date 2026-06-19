from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from models.models import Keyword
from .base_repository import BaseRepository

class KeywordRepository(BaseRepository[Keyword, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> List[Keyword]:
        return db.query(Keyword).filter(Keyword.project_id == project_id).all()

    def get_by_project_and_keyword(self, db: Session, *, project_id: UUID, keyword: str) -> Keyword:
        return db.query(Keyword).filter(
            Keyword.project_id == project_id,
            Keyword.keyword == keyword
        ).first()

keyword_repo = KeywordRepository(Keyword)
