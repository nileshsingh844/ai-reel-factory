import pytest
import uuid
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from workflow.models import Base, ReelProject, State
from workflow.state_machine import ProjectStateMachine, InvalidTransitionError

# --- Test Setup ---

@pytest.fixture(scope="function")
def db_session():
    """Fixture to set up a new in-memory SQLite database for each test function."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

@pytest.fixture
def state_machine(db_session):
    """Fixture to provide a ProjectStateMachine instance with a test database session."""
    return ProjectStateMachine(db_session)

# --- Test Cases ---

def test_create_project(state_machine, db_session):
    """
    Tests that a new project is created with the correct initial state and data.
    """
    topic = "Test Topic"
    project = state_machine.create_project(topic)

    # Verify the returned object
    assert project.uuid is not None
    assert project.topic == topic
    assert project.state == State.CREATED.value
    assert project.payload == {"topic": topic}
    assert len(project.history) == 1
    assert project.history[0]["to_state"] == State.CREATED.value

    # Verify the object was persisted correctly
    persisted_project = db_session.query(ReelProject).filter(ReelProject.uuid == project.uuid).first()
    assert persisted_project is not None
    assert persisted_project.state == State.CREATED.value

def test_valid_transition(state_machine, db_session):
    """
    Tests that a valid state transition is successful and persists all changes.
    """
    project = state_machine.create_project("Valid Transition Test")
    
    new_payload = {"script": "This is a test script."}
    
    updated_project = state_machine.transition_to(
        project_uuid=project.uuid,
        new_state=State.SCRIPT_READY,
        payload_update=new_payload
    )

    # Verify the returned object
    assert updated_project.state == State.SCRIPT_READY.value
    assert updated_project.payload["script"] == "This is a test script."
    assert len(updated_project.history) == 2
    assert updated_project.history[1]["from_state"] == State.CREATED.value
    assert updated_project.history[1]["to_state"] == State.SCRIPT_READY.value

    # Verify persistence
    persisted_project = db_session.query(ReelProject).first()
    assert persisted_project.state == State.SCRIPT_READY.value
    assert persisted_project.payload["topic"] == "Valid Transition Test" # Check that old payload is preserved
    assert persisted_project.payload["script"] == "This is a test script."
    assert len(persisted_project.history) == 2

def test_invalid_transition(state_machine):
    """
    Tests that an invalid state transition raises an InvalidTransitionError.
    """
    project = state_machine.create_project("Invalid Transition Test")

    with pytest.raises(InvalidTransitionError) as excinfo:
        # This is an invalid jump, e.g., from CREATED to VIDEOS_READY
        state_machine.transition_to(
            project_uuid=project.uuid,
            new_state=State.VIDEOS_READY
        )
    
    assert "Invalid state transition" in str(excinfo.value)

def test_transition_to_failed(state_machine, db_session):
    """
    Tests that a project can transition to the FAILED state from any other state.
    """
    project = state_machine.create_project("Failure Test")
    
    # Transition from CREATED to FAILED
    error_msg = "Could not generate script."
    failed_project = state_machine.transition_to(
        project_uuid=project.uuid,
        new_state=State.FAILED,
        error_message=error_msg
    )

    assert failed_project.state == State.FAILED.value
    assert len(failed_project.history) == 2
    assert failed_project.history[1]["message"] == error_msg

    # Verify persistence
    persisted_project = db_session.query(ReelProject).first()
    assert persisted_project.state == State.FAILED.value

def test_transition_not_found(state_machine):
    """
    Tests that attempting to transition a non-existent project raises a ValueError.
    """
    with pytest.raises(ValueError) as excinfo:
        state_machine.transition_to(str(uuid.uuid4()), State.COMPLETED)
    
    assert "not found" in str(excinfo.value)
