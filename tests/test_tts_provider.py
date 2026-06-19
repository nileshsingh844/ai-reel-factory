import pytest
import os
from unittest.mock import patch, AsyncMock

from providers.tts_provider import EdgeTTSProvider, PiperProvider
from providers.tts_models import TTSConfig
from config.settings import StorageSettings

@pytest.fixture
def storage_settings(tmp_path) -> StorageSettings:
    """Provides a fixture for storage settings using a temporary directory."""
    hot_path = tmp_path / "hot"
    hot_path.mkdir()
    return StorageSettings(HOT_PATH=str(hot_path))

@pytest.fixture
def edge_tts_provider(storage_settings: StorageSettings) -> EdgeTTSProvider:
    """Provides a fixture for the EdgeTTSProvider."""
    return EdgeTTSProvider(storage_settings)

@pytest.fixture
def piper_tts_provider(storage_settings: StorageSettings) -> PiperProvider:
    """Provides a fixture for the PiperProvider."""
    return PiperProvider(storage_settings)

@pytest.mark.asyncio
async def test_edge_tts_generate_speech_success(edge_tts_provider: EdgeTTSProvider):
    """
    Tests successful speech generation with EdgeTTSProvider.
    """
    config = TTSConfig(
        text="Hello world",
        voice="en-US-AriaNeural",
        rate="+10%",
        pitch="-5Hz",
        style="cheerful"
    )
    
    with patch("asyncio.create_subprocess_exec") as mock_subprocess:
        # Mock the subprocess call
        mock_process = AsyncMock()
        mock_process.communicate.return_value = (b'stdout', b'stderr')
        mock_process.returncode = 0
        mock_subprocess.return_value = mock_process
        
        result = await edge_tts_provider.generate_speech(config)
        
        assert result is not None
        assert os.path.exists(result.file_path)
        
        # Check if the command was constructed correctly
        mock_subprocess.assert_called_once()
        called_args = mock_subprocess.call_args[0]
        assert "edge-tts" in called_args
        assert "--text" in called_args and "Hello world" in called_args
        assert "--voice" in called_args and "en-US-AriaNeural" in called_args
        assert "--rate" in called_args and "+10%" in called_args
        assert "--pitch" in called_args and "-5Hz" in called_args
        assert "--style" in called_args and "cheerful" in called_args

@pytest.mark.asyncio
async def test_edge_tts_cache_hit(edge_tts_provider: EdgeTTSProvider):
    """
    Tests that an existing audio file is used instead of re-generating.
    """
    config = TTSConfig(text="Cache test")
    
    # Pre-create the expected file
    expected_path = edge_tts_provider._generate_file_path(config, "edge", "mp3")
    with open(expected_path, "w") as f:
        f.write("dummy audio")

    with patch("asyncio.create_subprocess_exec") as mock_subprocess:
        result = await edge_tts_provider.generate_speech(config)
        
        assert result is not None
        assert result.file_path == expected_path
        # Ensure the subprocess was NOT called
        mock_subprocess.assert_not_called()

@pytest.mark.asyncio
async def test_edge_tts_failure(edge_tts_provider: EdgeTTSProvider):
    """
    Tests failure handling in EdgeTTSProvider.
    """
    config = TTSConfig(text="This will fail")
    
    with patch("asyncio.create_subprocess_exec") as mock_subprocess:
        # Mock a failed subprocess call
        mock_process = AsyncMock()
        mock_process.communicate.return_value = (b'', b'Error message')
        mock_process.returncode = 1
        mock_subprocess.return_value = mock_process
        
        result = await edge_tts_provider.generate_speech(config)
        
        assert result is None

# Basic test for the Piper placeholder
@pytest.mark.asyncio
async def test_piper_placeholder(piper_tts_provider: PiperProvider):
    """
    Tests the placeholder implementation of the PiperProvider.
    """
    config = TTSConfig(text="Piper test")
    result = await piper_tts_provider.generate_speech(config)
    
    assert result is not None
    assert "piper" in result.file_path
    assert os.path.exists(result.file_path)
