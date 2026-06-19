from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional

from models.models import RenderOutput
from .base_repository import BaseRepository

class RenderOutputRepository(BaseRepository[RenderOutput, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> Optional[RenderOutput]:
        return db.query(RenderOutput).filter(RenderOutput.project_id == project_id).first()

render_output_repo = RenderOutputRepository(RenderOutput)
