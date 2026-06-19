from __future__ import annotations
from pydantic import BaseModel, Field, HttpUrl, ConfigDict
from typing import List, Optional

class VideoAsset(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    A standardized model for a single video asset from a stock media provider.
    """
    provider: str = Field(..., description="The name of the provider (e.g., 'pexels', 'pixabay').")
    video_id: str = Field(..., description="The unique identifier for the video on the provider's platform.")
    url: HttpUrl = Field(..., description="The URL to the provider's page for this video.")
    download_url: HttpUrl = Field(..., description="The direct URL to download the video file.")
    description: Optional[str] = Field(None, description="A brief description of the video.")
    duration: int = Field(..., description="The duration of the video in seconds.")
    width: int = Field(..., description="The width of the video in pixels.")
    height: int = Field(..., description="The height of the video in pixels.")

    @property
    def is_vertical(self) -> bool:
        """Returns True if the video is vertical (height > width)."""
        return self.height > self.width

class VideoSearchResult(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents the result of a video search, including a list of assets.
    """
    query: str
    videos: List[VideoAsset]
