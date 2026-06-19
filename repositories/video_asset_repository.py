from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from models.models import VideoAsset
from .base_repository import BaseRepository

class VideoAssetRepository(BaseRepository[VideoAsset, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> List[VideoAsset]:
        return db.query(VideoAsset).filter(VideoAsset.project_id == project_id).all()

video_asset_repo = VideoAssetRepository(VideoAsset)
