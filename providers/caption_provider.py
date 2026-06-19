from __future__ import annotations
import logging
import os
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional

from faster_whisper import WhisperModel

from config.settings import StorageSettings, WhisperSettings
from .caption_models import Subtitle, SubtitleSegment, Timestamp, TranscriptionResult

logger = logging.getLogger(__name__)

def _format_timestamp(seconds: float) -> str:
    """Formats time in seconds to SRT/VTT timestamp format."""
    assert seconds >= 0, "non-negative timestamp expected"
    milliseconds = round(seconds * 1000.0)
    hours = milliseconds // 3_600_000
    milliseconds %= 3_600_000
    minutes = milliseconds // 60_000
    milliseconds %= 60_000
    seconds = milliseconds // 1_000
    milliseconds %= 1_000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

class BaseCaptionProvider(ABC):
    """Abstract base class for all caption/subtitle providers."""

    @abstractmethod
    async def generate_captions(self, audio_path: Path) -> List[Subtitle]:
        """Transcribes an audio file and returns a list of Subtitle objects."""
        pass

    def write_srt_file(self, subtitles: List[Subtitle], output_path: Path):
        """Writes a list of Subtitle objects to an SRT file."""
        srt_content = ""
        for i, sub in enumerate(subtitles, 1):
            start = _format_timestamp(sub.start)
            end = _format_timestamp(sub.end)
            srt_content += f"{i}\n{start} --> {end}\n{sub.text.strip()}\n\n"
        
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(srt_content)
            logger.info(f"Generated SRT file at {output_path}")
        except IOError as e:
            logger.exception(f"Failed to write SRT file at {output_path}")

class FasterWhisperProvider(BaseCaptionProvider):
    """
    Concrete implementation using the faster-whisper library.
    This runs the model locally on the CPU.
    """
    _model: Optional[WhisperModel] = None

    def __init__(self, whisper_settings: WhisperSettings):
        self.settings = whisper_settings
        # Note: Model initialization is synchronous and can be slow.
        # In a real application, this should be done at startup.
        self._model = WhisperModel(
            self.settings.MODEL_SIZE,
            device=self.settings.DEVICE,
            compute_type=self.settings.COMPUTE_TYPE
        )
        logger.info(f"Faster Whisper model initialized: {self.settings.MODEL_SIZE}")

    async def generate_captions(self, audio_path: Path) -> List[Subtitle]:
        if not self._model:
            logger.error("Whisper model is not initialized. Cannot generate captions.")
            return []
        
        try:
            logger.info(f"Starting transcription for {audio_path}...")
            # faster-whisper's transcribe is a generator, so we consume it into a list.
            # This is a blocking I/O-bound operation, but we run it in an async method.
            # For a high-performance server, you'd run this in a thread pool.
            segments, _ = self._model.transcribe(str(audio_path))
            
            subtitles = [
                Subtitle(start=s.start, end=s.end, text=s.text)
                for s in segments
            ]
            
            logger.info(f"Transcription successful for {audio_path}")
            return subtitles
        except Exception as e:
            logger.exception(f"An error occurred during transcription with Faster Whisper for {audio_path}")
            return []
