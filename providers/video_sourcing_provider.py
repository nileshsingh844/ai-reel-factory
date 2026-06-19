import logging
import os
from abc import ABC, abstractmethod
from typing import List, Set

import aiofiles
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from config.settings import ApiKeySettings, StorageSettings
from .video_sourcing_models import VideoAsset, VideoSearchResult

logger = logging.getLogger(__name__)

class BaseVideoSourcingProvider(ABC):
    """Abstract base class for all video sourcing providers."""

    def __init__(self, api_settings: ApiKeySettings, storage_settings: StorageSettings):
        self.api_settings = api_settings
        self.storage_settings = storage_settings
        self.client = httpx.AsyncClient(timeout=60.0)
        self._processed_ids: Set[str] = set()

    @abstractmethod
    async def search_videos(self, query: str, prefer_vertical: bool = True, quality: str = "hd") -> VideoSearchResult:
        """Search for videos based on a query and filters."""
        pass

    def _filter_and_sort(self, videos: List[VideoAsset], prefer_vertical: bool) -> List[VideoAsset]:
        """
        Filters out already processed videos and sorts them.
        If prefer_vertical is True, vertical videos are prioritized.
        """
        # Deduplicate
        unique_videos = [v for v in videos if f"{v.provider}-{v.video_id}" not in self._processed_ids]
        
        # Sort
        if prefer_vertical:
            return sorted(unique_videos, key=lambda v: v.is_vertical, reverse=True)
        return unique_videos

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def download_video(self, video_asset: VideoAsset) -> str:
        """
        Downloads a video asset to the hot storage path.
        Returns the local file path.
        Caches the video by checking for existing files.
        """
        file_name = f"{video_asset.provider}_{video_asset.video_id}.mp4"
        local_path = os.path.join(self.storage_settings.HOT_PATH, file_name)

        if os.path.exists(local_path):
            logger.info(f"Video {file_name} already exists in cache. Skipping download.")
            self._processed_ids.add(f"{video_asset.provider}-{video_asset.video_id}")
            return local_path

        logger.info(f"Downloading video {video_asset.video_id} from {video_asset.provider} to {local_path}")
        try:
            async with self.client.stream("GET", video_asset.download_url) as response:
                response.raise_for_status()
                async with aiofiles.open(local_path, 'wb') as f:
                    async for chunk in response.aiter_bytes():
                        await f.write(chunk)
            
            self._processed_ids.add(f"{video_asset.provider}-{video_asset.video_id}")
            logger.info(f"Successfully downloaded {file_name}.")
            return local_path
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error downloading {video_asset.download_url}: {e}")
            raise
        except Exception as e:
            logger.exception(f"An unexpected error occurred during video download for {video_asset.video_id}")
            raise

class PexelsProvider(BaseVideoSourcingProvider):
    """Concrete implementation for the Pexels API."""
    
    async def search_videos(self, query: str, prefer_vertical: bool = True, quality: str = "hd") -> VideoSearchResult:
        url = "https://api.pexels.com/videos/search"
        headers = {"Authorization": self.api_settings.PEXELS_API_KEY}
        params = {"query": query, "per_page": 15}
        if prefer_vertical:
            params["orientation"] = "portrait"

        try:
            response = await self.client.get(url, headers=headers, params=params)
            response.raise_for_status()
            data = response.json()

            assets = []
            for video_data in data.get("videos", []):
                # Find the best quality video file link
                video_files = video_data.get("video_files", [])
                best_file = next((f for f in video_files if f.get("quality") == quality), None)
                if not best_file:
                    best_file = video_files[0] if video_files else None

                if best_file:
                    assets.append(
                        VideoAsset(
                            provider="pexels",
                            video_id=str(video_data["id"]),
                            url=video_data["url"],
                            download_url=best_file["link"],
                            description=video_data.get("user", {}).get("name"),
                            duration=video_data["duration"],
                            width=video_data["width"],
                            height=video_data["height"]
                        )
                    )
            
            filtered_assets = self._filter_and_sort(assets, prefer_vertical)
            return VideoSearchResult(query=query, videos=filtered_assets)

        except httpx.HTTPStatusError as e:
            logger.error(f"Pexels API error: {e.response.status_code} - {e.response.text}")
            return VideoSearchResult(query=query, videos=[])
        except Exception as e:
            logger.exception("An unexpected error occurred during Pexels search")
            return VideoSearchResult(query=query, videos=[])

class PixabayProvider(BaseVideoSourcingProvider):
    """Concrete implementation for the Pixabay API."""

    async def search_videos(self, query: str, prefer_vertical: bool = True, quality: str = "hd") -> VideoSearchResult:
        url = "https://pixabay.com/api/videos/"
        params = {
            "key": self.api_settings.PIXABAY_API_KEY,
            "q": query,
            "per_page": 15
        }
        # Pixabay doesn't have a direct orientation filter for videos, so we filter manually

        try:
            response = await self.client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            assets = []
            for video_data in data.get("hits", []):
                video_quality_options = video_data.get("videos", {})
                # Pixabay provides different sizes, e.g., "large", "medium"
                # We'll try to find one that matches the "hd" notion, falling back to the largest
                video_url = (video_quality_options.get("large") or video_quality_options.get("medium") or {}).get("url")
                
                if video_url:
                    assets.append(
                        VideoAsset(
                            provider="pixabay",
                            video_id=str(video_data["id"]),
                            url=video_data["pageURL"],
                            download_url=video_url,
                            description=video_data.get("tags"),
                            duration=video_data["duration"],
                            width=video_data["videos"]["large"]["width"],
                            height=video_data["videos"]["large"]["height"]
                        )
                    )
            
            filtered_assets = self._filter_and_sort(assets, prefer_vertical)
            return VideoSearchResult(query=query, videos=filtered_assets)

        except httpx.HTTPStatusError as e:
            logger.error(f"Pixabay API error: {e.response.status_code} - {e.response.text}")
            return VideoSearchResult(query=query, videos=[])
        except Exception as e:
            logger.exception("An unexpected error occurred during Pixabay search")
            return VideoSearchResult(query=query, videos=[])
