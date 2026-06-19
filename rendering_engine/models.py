from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Literal

class Asset(BaseModel):
    """Represents an input file (video or audio) for the rendering engine."""
    model_config = ConfigDict(strict=True)
    path: str = Field(..., description="The absolute path to the media file.")

class Effect(BaseModel):
    """Base model for an effect to be applied to a video clip."""
    model_config = ConfigDict(strict=True)
    type: str

class ZoomPanEffect(Effect):
    """
    Defines a Ken Burns-style zoom and pan effect.
    Zooms from a starting rectangle to an ending rectangle over the clip's duration.
    Rectangles are defined by their top-left corner (x, y) and dimensions (w, h).
    """
    type: Literal["zoompan"] = "zoompan"
    zoom: float = Field(1.5, description="Zoom level, e.g., 1.5 is a 50% zoom.")
    x_start: str = Field("iw/2-(iw/zoom/2)", description="Starting x position expression.")
    y_start: str = Field("ih/2-(ih/zoom/2)", description="Starting y position expression.")
    x_end: str = Field("iw/2-(iw/zoom/2)", description="Ending x position expression.")
    y_end: str = Field("ih/2-(ih/zoom/2)", description="Ending y position expression.")

class VideoClip(BaseModel):
    """Represents a segment of a video asset on the timeline."""
    model_config = ConfigDict(strict=True)
    asset: Asset
    start_time: float = Field(0.0, description="The time in the source asset to start the clip from.")
    duration: float = Field(..., description="How long this clip should last in the final video.")
    effects: List[Effect] = Field(default_factory=list, description="A list of effects to apply to this clip.")

class Transition(BaseModel):
    """Represents a transition between two video clips."""
    model_config = ConfigDict(strict=True)
    type: Literal["crossfade"] = "crossfade"
    duration: float = Field(0.5, description="The duration of the transition in seconds.")

class VideoTrack(BaseModel):
    """A sequence of video clips and transitions."""
    model_config = ConfigDict(strict=True)
    clips: List[VideoClip]
    transitions: List[Transition] = Field(default_factory=list, description="Transitions between clips. Should have n-1 transitions for n clips.")

class AudioTrack(BaseModel):
    """Represents an audio asset on the timeline."""
    model_config = ConfigDict(strict=True)
    asset: Asset
    volume: float = Field(1.0, description="Volume level, where 1.0 is original volume.")
    start_time: float = Field(0.0, description="When the audio should start playing in the final video.")

class SubtitleTrack(BaseModel):
    """Represents a subtitle file to be burned into the video."""
    model_config = ConfigDict(strict=True)
    asset: Asset
    style: Optional[str] = Field(None, description="FFmpeg style string for subtitle appearance.")

class Timeline(BaseModel):
    """
    The main declarative model for the entire video to be rendered.
    """
    model_config = ConfigDict(strict=True)
    video_track: VideoTrack
    voiceover_track: Optional[AudioTrack] = None
    music_track: Optional[AudioTrack] = None
    subtitle_track: Optional[SubtitleTrack] = None
    output_path: str
    width: int = 1080
    height: int = 1920
    fps: int = 30
