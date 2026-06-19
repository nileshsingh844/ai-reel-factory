from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional

from models.models import TimelineAsset
from .base_repository import BaseRepository

class TimelineAssetRepository(BaseRepository[TimelineAsset, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> Optional[TimelineAsset]:
        return db.query(TimelineAsset).filter(TimelineAsset.project_id == project_id).first()

timeline_asset_repo = TimelineAssetRepository(TimelineAsset)
