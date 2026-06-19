from .models import State

# --- State Transition Rules ---

VALID_TRANSITIONS: dict[State, list[State]] = {
    State.CREATED: [State.SCRIPT_READY],
    State.SCRIPT_READY: [State.KEYWORDS_READY],
    State.KEYWORDS_READY: [State.VIDEOS_READY],
    State.VIDEOS_READY: [State.VOICE_READY],
    State.VOICE_READY: [State.CAPTIONS_READY],
    State.CAPTIONS_READY: [State.TIMELINE_READY],
    State.TIMELINE_READY: [State.RENDERING],
    State.RENDERING: [State.COMPLETED],
    State.COMPLETED: [],  # Terminal state
    State.FAILED: [],      # Terminal state
}

def is_valid_transition(from_state: State, to_state: State) -> bool:
    """
    Checks if transitioning from one state to another is allowed.
    A project can transition to FAILED from any state.
    """
    if to_state == State.FAILED:
        return True
        
    if from_state not in VALID_TRANSITIONS:
        return False
        
    return to_state in VALID_TRANSITIONS[from_state]
