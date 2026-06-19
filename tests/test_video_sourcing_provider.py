import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import os

from providers.video_sourcing_provider import PexelsProvider, PixabayProvider
from providers.video_sourcing_models import VideoAsset
from config.settings import ApiKeySettings, StorageSettings

@pytest.fixture
def api_settings() -> ApiKeySettings:
    return ApiKeySettings(PEXELS_API_KEY="test_pexels_key", PIXABAY_API_KEY="test_pixabay_key")

@pytest.fixture
def storage_settings(tmp_path) -> StorageSettings:
    hot_path = tmp_path / "hot"
    hot_path.mkdir()
    return StorageSettings(HOT_PATH=str(hot_path))

@pytest.fixture
def pexels_provider(api_settings: ApiKeySettings, storage_settings: StorageSettings) -> PexelsProvider:
    return PexelsProvider(api_settings, storage_settings)

@pytest.fixture
def pixabay_provider(api_settings: ApiKeySettings, storage_settings: StorageSettings) -> PixabayProvider:
    return PixabayProvider(api_settings, storage_settings)

@pytest.fixture
def mock_pexels_response():
    return {
        "videos": [
            {
                "id": 1, "width": 1080, "height": 1920, "url": "http://pexels.com/v/1", "duration": 10,
                "user": {"name": "Pexels User"},
                "video_files": [{"quality": "hd", "link": "http://download.com/1.mp4"}]
            },
            {
                "id": 2, "width": 1920, "height": 1080, "url": "http://pexels.com/v/2", "duration": 15,
                "user": {"name": "Pexels User 2"},
                "video_files": [{"quality": "hd", "link": "http://download.com/2.mp4"}]
            }
        ]
    }

@pytest.mark.asyncio
async def test_pexels_search_vertical_preference(pexels_provider: PexelsProvider, mock_pexels_response):
    with patch("httpx.AsyncClient.get") as mock_get:
        mock_get.return_value = AsyncMock(status_code=200, json=lambda: mock_pexels_response)
        
        result = await pexels_provider.search_videos("nature", prefer_vertical=True)
        
        # Verify API call params
        mock_get.assert_called_with(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": "test_pexels_key"},
            params={"query": "nature", "per_page": 15, "orientation": "portrait"}
        )
        
        assert len(result.videos) == 2
        # The vertical video (height > width) should be first
        assert result.videos[0].video_id == "1"
        assert result.videos[0].is_vertical

@pytest.mark.asyncio
async def test_video_download_and_cache(pexels_provider: PexelsProvider, storage_settings: StorageSettings):
    video_asset = VideoAsset(
        provider="pexels", video_id="123", url="http://a.b", 
        download_url="http://download.com/123.mp4", description="test", 
        duration=5, width=1080, height=1920
    )
    
    # Mock the download
    mock_video_content = b"video data"
    with patch("httpx.AsyncClient.stream") as mock_stream:
        # Set up a mock context manager
        async_context_manager = AsyncMock()
        async_context_manager.__aenter__.return_value = MagicMock(
            status_code=200,
            aiter_bytes=lambda: (c for c in [mock_video_content]) # Simple async iterator
        )
        async_context_manager.__aenter__.return_value.raise_for_status = MagicMock()
        mock_stream.return_value = async_context_manager

        # First download
        file_path = await pexels_provider.download_video(video_asset)
        
        assert os.path.exists(file_path)
        with open(file_path, "rb") as f:
            assert f.read() == mock_video_content
        
        # Second download (should hit cache)
        mock_stream.reset_mock()
        file_path_cached = await pexels_provider.download_video(video_asset)
        
        assert file_path_cached == file_path
        mock_stream.assert_not_called() # Ensure no new download was attempted

@pytest.mark.asyncio
async def test_deduplication(pexels_provider: PexelsProvider, mock_pexels_response):
    video_asset = VideoAsset(
        provider="pexels", video_id="1", url="http://a.b", 
        download_url="http://download.com/1.mp4", description="test", 
        duration=5, width=1080, height=1920
    )
    # "Download" a video to add its ID to the processed set
    pexels_provider._processed_ids.add(f"{video_asset.provider}-{video_asset.video_id}")

    with patch("httpx.AsyncClient.get") as mock_get:
        mock_get.return_value = AsyncMock(status_code=200, json=lambda: mock_pexels_response)
        
        result = await pexels_provider.search_videos("nature")
        
        # Video with ID 1 should be filtered out
        assert len(result.videos) == 1
        assert result.videos[0].video_id == "2"
