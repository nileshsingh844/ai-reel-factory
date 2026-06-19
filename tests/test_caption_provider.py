import pytest
from unittest.mock import patch, MagicMock, Mock
from typing import Generator

from providers.caption_provider import FasterWhisperProvider, _format_timestamp
from providers.caption_models import TranscriptionResult
from config.settings import WhisperSettings, StorageSettings

@pytest.fixture
def whisper_settings() -> WhisperSettings:
    return WhisperSettings(MODEL_SIZE="tiny", COMPUTE_TYPE="int8", DEVICE="cpu")

@pytest.fixture
def storage_settings(tmp_path) -> StorageSettings:
    hot_path = tmp_path / "hot"
    (hot_path / "subtitles").mkdir(parents=True, exist_ok=True)
    return StorageSettings(HOT_PATH=str(hot_path))

def mock_segment(start: float, end: float, text: str, words: list):
    """Factory for creating mock segment objects."""
    mock_seg = Mock()
    mock_seg.start = start
    mock_seg.end = end
    mock_seg.text = text
    mock_seg.words = [Mock(start=w[0], end=w[1], word=w[2]) for w in words]
    return mock_seg

@pytest.fixture
def mock_transcribe_result() -> tuple[Generator, Mock]:
    """Mocks the return value of model.transcribe()."""
    info = Mock()
    info.language = "en"
    info.language_probability = 0.99
    info.duration = 5.0
    
    segments = [
        mock_segment(0.0, 2.5, "Hello world.", [(0.1, 0.5, "Hello"), (0.6, 1.1, "world.")]),
        mock_segment(2.5, 5.0, "This is a test.", [(2.6, 3.0, "This"), (3.1, 3.3, "is"), (3.4, 3.5, "a"), (3.6, 4.0, "test.")]),
    ]
    
    return (s for s in segments), info

@patch("faster_whisper.WhisperModel")
def test_faster_whisper_transcribe_success(mock_whisper_model, whisper_settings, mock_transcribe_result):
    """Tests a successful transcription call."""
    # Arrange
    mock_whisper_model.return_value.transcribe.return_value = mock_transcribe_result
    provider = FasterWhisperProvider(whisper_settings)
    
    # Act
    result = provider.transcribe("dummy_audio.mp3")

    # Assert
    assert isinstance(result, TranscriptionResult)
    assert result.language == "en"
    assert len(result.segments) == 2
    assert result.segments[0].text == "Hello world."
    assert len(result.segments[0].words) == 2
    assert result.segments[0].words[0].word == "Hello"

def test_format_timestamp():
    """Tests the timestamp formatting utility."""
    assert _format_timestamp(0) == "00:00:00,000"
    assert _format_timestamp(12.345) == "00:00:12,345"
    assert _format_timestamp(3661.1) == "01:01:01,100"

def test_srt_generation(storage_settings, mock_transcribe_result):
    """Tests the generation of an SRT file from a transcription result."""
    # Arrange
    provider = FasterWhisperProvider(WhisperSettings()) # Dummy provider for formatting methods
    transcription, _ = mock_transcribe_result
    result_model = TranscriptionResult(language="en", language_probability=0.99, duration=5.0, segments=list(transcription))
    audio_path = "test.wav"

    # Act
    srt_path = provider.generate_srt_file(result_model, audio_path, storage_settings)

    # Assert
    assert srt_path.endswith(".srt")
    with open(srt_path, "r", encoding="utf-8") as f:
        content = f.read()
        assert "1\n00:00:00,000 --> 00:00:02,500\nHello world.\n\n" in content
        assert "2\n00:00:02,500 --> 00:00:05,000\nThis is a test.\n\n" in content
