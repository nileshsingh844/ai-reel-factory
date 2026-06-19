import uuid
import datetime
import logging
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional

from .models import ReelProject, State
from .transitions import is_valid_transition

logger = logging.getLogger(__name__)

class InvalidTransitionError(Exception):
    """Custom exception for invalid state transitions."""
    pass

class ProjectStateMachine:
    """
    Manages the lifecycle of a ReelProject, ensuring valid state transitions
    and persisting changes to the database.
    """
    def __init__(self, db_session: Session):
        self.db = db_session

    def create_project(self, topic: str) -> ReelProject:
        """
        Creates a new project in the CREATED state and persists it.
        """
        project_uuid = str(uuid.uuid4())
        initial_history = [{
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "from_state": None,
            "to_state": State.CREATED.value,
            "message": "Project created."
        }]
        
        new_project = ReelProject(
            uuid=project_uuid,
            topic=topic,
            state=State.CREATED.value,
            history=initial_history,
            payload={"topic": topic}
        )
        self.db.add(new_project)
        self.db.commit()
        self.db.refresh(new_project)
        logger.info(f"Created new project {new_project.uuid} for topic '{topic}'.")
        return new_project

    def transition_to(
        self, 
        project_uuid: str, 
        new_state: State, 
        payload_update: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None
    ) -> ReelProject:
        """
        Transitions a project to a new state if the transition is valid.
        Logs the transition and updates the payload.
        """
        project = self.db.query(ReelProject).filter(ReelProject.uuid == project_uuid).first()
        if not project:
            raise ValueError(f"Project with UUID {project_uuid} not found.")

        current_state = State(project.state)
        
        if not is_valid_transition(current_state, new_state):
            msg = f"Invalid state transition for project {project_uuid} from {current_state.value} to {new_state.value}."
            logger.error(msg)
            raise InvalidTransitionError(msg)

        # Update history
        history_entry = {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "from_state": current_state.value,
            "to_state": new_state.value,
        }
        if error_message:
            history_entry["message"] = error_message
        
        # SQLAlchemy requires creating a new list to detect the change
        project.history = list(project.history) + [history_entry]
        
        # Update payload
        if payload_update:
            # Create a new dict to ensure SQLAlchemy detects the mutation
            new_payload = dict(project.payload)
            new_payload.update(payload_update)
            project.payload = new_payload
            
        # Update state
        project.state = new_state.value
        
        self.db.commit()
        self.db.refresh(project)
        logger.info(f"Transitioned project {project_uuid} from {current_state.value} to {new_state.value}.")
        return project
