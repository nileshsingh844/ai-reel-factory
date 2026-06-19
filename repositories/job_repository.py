from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional

from models.models import Job
from .base_repository import BaseRepository

class JobRepository(BaseRepository[Job, None, None]):
    def get_by_project_id(self, db: Session, *, project_id: UUID) -> List[Job]:
        return db.query(Job).filter(Job.project_id == project_id).all()

    def get_by_project_and_task(self, db: Session, *, project_id: UUID, task_name: str) -> Optional[Job]:
        return db.query(Job).filter(
            Job.project_id == project_id,
            Job.task_name == task_name
        ).first()

    def get_pending_jobs(self, db: Session) -> List[Job]:
        return db.query(Job).filter(Job.status == "pending").all()

    def get_by_status(self, db: Session, *, status: str) -> List[Job]:
        return db.query(Job).filter(Job.status == status).all()

job_repo = JobRepository(Job)
