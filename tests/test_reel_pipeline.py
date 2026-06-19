import asyncio
from pathlib import Path
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from providers.llm_models import LLMScriptResponse
from rendering_engine.models import Subtitle

# Make sure providers and other modules are in the python path
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))

from orchestrator.pipeline import ReelPipeline


@pytest.mark.asyncio
async def test_create_reel_workflow():
    """
    Tests the full, successful workflow of the ReelPipeline.
    """
    # 1. Setup Mocks
    mock_llm_provider = AsyncMock()
    mock_video_provider = AsyncMock()
    mock_tts_provider = AsyncMock()
    mock_caption_provider = AsyncMock()
    mock_renderer = AsyncMock()
    mock_storage_path = MagicMock(spec=Path)
    
    # Mock the behavior of the Path object
    mock_reel_assets_path = MagicMock(spec=Path)
    mock_storage_path.__truediv__.return_value = mock_reel_assets_path

    # Define return values for the mocks
    mock_llm_provider.generate_script_and_keywords.return_value = LLMScriptResponse(
        script="This is a test script.",
        search_keywords=["keyword1", "keyword2"]
    )
    mock_video_provider.download_clips_for_keywords.return_value = [
        Path("/fake/video1.mp4"),
        Path("/fake/video2.mp4")
    ]
    mock_tts_provider.generate_voiceover.return_value = Path("/fake/voiceover.mp3")
    mock_caption_provider.generate_captions.return_value = [
        Subtitle(start=0.0, end=1.0, text="Hello"),
        Subtitle(start=1.0, end=2.0, text="World")
    ]
    mock_renderer.render.return_value = Path("/fake/final_reel.mp4")

    # 2. Instantiate the Pipeline with mocks
    pipeline = ReelPipeline(
        llm_provider=mock_llm_provider,
        video_sourcing_provider=mock_video_provider,
        tts_provider=mock_tts_provider,
        caption_provider=mock_caption_provider,
        renderer=mock_renderer,
        storage_path=mock_storage_path
    )

    # 3. Execute the method under test
    topic = "Test Topic"
    style = "Informative"
    voice = "en-US-AriaNeural"
    duration = 10
    
    result_path = await pipeline.create_reel(topic, style, voice, duration)

    # 4. Assertions
    # Check that each provider was called once with the correct arguments
    mock_llm_provider.generate_script_and_keywords.assert_called_once_with(topic, style)
    
    mock_video_provider.download_clips_for_keywords.assert_called_once_with(
        ["keyword1", "keyword2"],
        2 # duration // 5
    )

    mock_reel_assets_path.mkdir.assert_called_once_with(exist_ok=True, parents=True)
    
    mock_tts_provider.generate_voiceover.assert_called_once_with(
        text="This is a test script.",
        voice=voice,
        output_path=mock_reel_assets_path / "voiceover.mp3"
    )

    mock_caption_provider.generate_captions.assert_called_once_with(
        Path("/fake/voiceover.mp3")
    )
    
    # Check that the renderer was called (we don't need to assert the timeline details here)
    mock_renderer.render.assert_called_once()
    
    # Check the final result
    assert result_path == Path("/fake/final_reel.mp4")
