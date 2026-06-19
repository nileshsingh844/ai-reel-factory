from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional

from models.models import AudioAsset
from .base_repository import BaseRepository

class AudioAssetRepository(BaseRepository[AudioAsset, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> Optional[AudioAsset]:
        return db.query(AudioAsset).filter(AudioAsset.project_id == project_id).first()

audio_asset_repo = AudioAssetRepository(AudioAsset)
