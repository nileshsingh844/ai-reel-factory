from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import List

class Subtitle(BaseModel):
    """A single subtitle segment with start time, end time, and text."""
    start: float = Field(..., description="Start time of the subtitle in seconds.")
    end: float = Field(..., description="End time of the subtitle in seconds.")
    text: str = Field(..., description="The text content of the subtitle.")

class Timestamp(BaseModel):
    """Represents a single timestamped word."""
    model_config = ConfigDict(strict=True)
    start: float = Field(..., description="Start time of the word in seconds.")
    end: float = Field(..., description="End time of the word in seconds.")
    word: str = Field(..., description="The transcribed word.")

class SubtitleSegment(BaseModel):
    """Represents a single segment of subtitles (akin to a sentence or phrase)."""
    model_config = ConfigDict(strict=True)
    start: float = Field(..., description="Start time of the segment in seconds.")
    end: float = Field(..., description="End time of the segment in seconds.")
    text: str = Field(..., description="The transcribed text of the segment.")
    words: List[Timestamp] = Field(default_factory=list, description="List of word-level timestamps for the segment.")

class TranscriptionResult(BaseModel):
    """Represents the full result of a transcription job."""
    model_config = ConfigDict(strict=True)
    language: str = Field(..., description="The detected language of the audio.")
    language_probability: float = Field(..., description="The probability of the detected language.")
    duration: float = Field(..., description="The duration of the audio in seconds.")
    segments: List[SubtitleSegment] = Field(..., description="A list of transcribed segments.")
