from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class TTSConfig(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    A standardized model for Text-to-Speech configuration.
    """
    text: str = Field(..., description="The text to be converted to speech.")
    voice: str = Field("en-US-AriaNeural", description="The voice model to use.")
    rate: str = Field("default", description="The speed of the speech (e.g., 'default', 'slow', 'fast', '+20%').")
    pitch: str = Field("default", description="The pitch of the speech (e.g., 'default', 'low', 'high', '+10Hz').")
    style: Optional[str] = Field(None, description="The emotional style or preset for the voice (e.g., 'cheerful', 'sad'). Supported mainly by EdgeTTS.")
    output_path: Optional[str] = Field(None, description="The full path to save the generated audio file.")

class TTSResult(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents the result of a successful TTS generation.
    """
    file_path: str = Field(..., description="The absolute path to the generated audio file.")
    duration_seconds: float = Field(..., description="The duration of the audio in seconds.")
