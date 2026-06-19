import logging
import os
import asyncio
import wave
import hashlib

from abc import ABC, abstractmethod
from typing import Optional

from config.settings import StorageSettings
from .tts_models import TTSConfig, TTSResult

logger = logging.getLogger(__name__)

class BaseTTSProvider(ABC):
    """Abstract base class for all Text-to-Speech providers."""

    def __init__(self, storage_settings: StorageSettings):
        self.storage_settings = storage_settings
        self.audio_path = os.path.join(self.storage_settings.HOT_PATH, "audio")
        os.makedirs(self.audio_path, exist_ok=True)

    @abstractmethod
    async def generate_speech(self, config: TTSConfig) -> Optional[TTSResult]:
        """
        Generates speech from text based on the provided configuration.
        Returns the path to the audio file or None if generation failed.
        """
        pass

    def _generate_file_path(self, config: TTSConfig, provider_name: str, extension: str = "wav") -> str:
        """Creates a unique, deterministic file path based on the TTS config."""
        # Create a hash of the key generation parameters
        hash_input = f"{config.text}-{config.voice}-{config.rate}-{config.pitch}-{config.style}"
        config_hash = hashlib.md5(hash_input.encode()).hexdigest()
        
        file_name = f"{provider_name}_{config.voice}_{config_hash}.{extension}"
        return os.path.join(self.audio_path, file_name)

    def _get_audio_duration(self, file_path: str) -> float:
        """Calculates the duration of a WAV audio file."""
        try:
            with wave.open(file_path, 'rb') as wav_file:
                frames = wav_file.getnframes()
                rate = wav_file.getframerate()
                return frames / float(rate) if rate > 0 else 0.0
        except Exception:
            logger.warning(f"Could not determine duration for {file_path}. Defaulting to 0.0.")
            return 0.0

class EdgeTTSProvider(BaseTTSProvider):
    """
    Primary TTS provider using the edge-tts library.
    This provider calls the `edge-tts` command-line tool.
    """
    async def generate_speech(self, config: TTSConfig) -> Optional[TTSResult]:
        output_path = config.output_path or self._generate_file_path(config, "edge", "mp3")
        
        if os.path.exists(output_path):
            logger.info(f"Audio file {output_path} already exists. Skipping generation.")
            # Note: Duration calculation for MP3 is more complex than WAV.
            # For simplicity, we'll return a placeholder or use a library like mutagen.
            return TTSResult(file_path=output_path, duration_seconds=0.0)

        args = [
            "edge-tts",
            "--text", config.text,
            "--voice", config.voice,
            "--write-media", output_path,
        ]
        if config.rate != "default":
            args.extend(["--rate", config.rate])
        if config.pitch != "default":
            args.extend(["--pitch", config.pitch])
        if config.style:
            args.extend(["--style", config.style])
        
        logger.info(f"Generating speech with Edge-TTS: {' '.join(args)}")
        
        process = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            logger.error(f"Edge-TTS failed with code {process.returncode}: {stderr.decode()}")
            return None
        
        logger.info("Edge-TTS speech generation successful.")
        # As noted, duration calculation for MP3 is non-trivial.
        return TTSResult(file_path=output_path, duration_seconds=0.0) # Placeholder duration

class PiperProvider(BaseTTSProvider):
    """
    Fallback TTS provider using piper-tts.
    Requires downloading voice models.
    """
    # Note: Piper's direct Python API can be complex. For production, it's often
    # wrapped as a service. Here we simulate a CLI-like flow for simplicity.
    # A true implementation would require more setup for model management.
    
    async def generate_speech(self, config: TTSConfig) -> Optional[TTSResult]:
        logger.warning("PiperProvider is a fallback and its implementation is a placeholder.")
        # A real implementation would involve:
        # 1. A Piper server or a more direct Python API usage.
        # 2. Downloading the correct .onnx voice model for the config.voice.
        # 3. Generating a WAV file.
        output_path = config.output_path or self._generate_file_path(config, "piper", "wav")

        if os.path.exists(output_path):
             logger.info(f"Audio file {output_path} already exists. Skipping generation.")
             return TTSResult(file_path=output_path, duration_seconds=self._get_audio_duration(output_path))
        
        # This is a placeholder for the actual Piper generation logic
        try:
            # Simulate creating an empty file for demonstration purposes
            with open(output_path, 'w') as f:
                f.write("Piper WAV data placeholder")
            logger.info(f"Placeholder for Piper speech generated at {output_path}")
            duration = self._get_audio_duration(output_path)
            return TTSResult(file_path=output_path, duration_seconds=duration)
        except Exception as e:
            logger.error(f"Piper TTS placeholder failed: {e}")
            return None
