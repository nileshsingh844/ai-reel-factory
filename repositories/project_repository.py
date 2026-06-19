from sqlalchemy.orm import Session
from uuid import UUID
from typing import Optional

from models.models import Project
from .base_repository import BaseRepository
# NOTE: Pydantic schemas would be defined elsewhere, e.g., in a 'schemas' directory
# For now, we are just setting up the repository structure.

class ProjectRepository(BaseRepository[Project, None, None]):
    def get_by_uuid(self, db: Session, *, uuid: UUID) -> Optional[Project]:
        return db.query(Project).filter(Project.uuid == uuid).first()

# Instantiate the repository to be used in the application
project_repo = ProjectRepository(Project)
