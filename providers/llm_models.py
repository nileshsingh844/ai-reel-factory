from __future__ import annotations
from pydantic import BaseModel, Field, ConfigDict
from typing import List

class Script(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents a generated script for a reel, broken down by scenes.
    """
    title: str = Field(..., description="The overall title of the reel.")
    scenes: List[str] = Field(..., description="A list of strings, where each string is a scene or paragraph of the script.")

class Keywords(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents a list of keywords extracted from a script.
    """
    keywords: List[str] = Field(..., description="A list of 1-3 word keywords.")

class Caption(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents a generated social media caption for the reel.
    """
    text: str = Field(..., description="The full text of the caption.")

class Hashtags(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents a list of relevant hashtags.
    """
    hashtags: List[str] = Field(..., description="A list of hashtags, without the '#' symbol.")

class Metadata(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents all generated metadata for a reel.
    """
    script: Script
    keywords: Keywords
    caption: Caption
    hashtags: Hashtags

class ScriptAndKeywords(BaseModel):
    model_config = ConfigDict(strict=True)
    """
    Represents a combined response with script and keywords for efficient single-call generation.
    """
    script: str = Field(..., description="The full script text as a single string.")
    search_keywords: List[str] = Field(..., description="A list of keywords for video sourcing.")
