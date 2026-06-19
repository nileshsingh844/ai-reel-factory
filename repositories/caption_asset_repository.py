from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional

from models.models import CaptionAsset
from .base_repository import BaseRepository

class CaptionAssetRepository(BaseRepository[CaptionAsset, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> Optional[CaptionAsset]:
        return db.query(CaptionAsset).filter(CaptionAsset.project_id == project_id).first()

caption_asset_repo = CaptionAssetRepository(CaptionAsset)
