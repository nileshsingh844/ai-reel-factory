"""
The main orchestrator for creating a reel.
"""
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any

from rendering_engine.models import Timeline, VideoClip, AudioTrack, SubtitleTrack, Asset
from rendering_engine.renderer import Renderer
from providers.llm_provider import BaseLLMProvider
from providers.video_sourcing_provider import BaseVideoSourcingProvider
from providers.tts_provider import BaseTTSProvider
from providers.caption_provider import BaseCaptionProvider, Subtitle

logger = logging.getLogger(__name__)

class ReelPipeline:
    """
    Orchestrates the entire process of generating a reel from a topic.
    """
    def __init__(
        self,
        llm_provider: BaseLLMProvider,
        video_sourcing_provider: BaseVideoSourcingProvider,
        tts_provider: BaseTTSProvider,
        caption_provider: BaseCaptionProvider,
        renderer: Renderer,
        storage_path: Path,
    ):
        self.llm_provider = llm_provider
        self.video_sourcing_provider = video_sourcing_provider
        self.tts_provider = tts_provider
        self.caption_provider = caption_provider
        self.renderer = renderer
        self.storage_path = storage_path
        logger.info("ReelPipeline initialized with all providers.")

    async def create_reel(
        self,
        topic: str,
        style: str,
        voice: str,
        duration_seconds: int = 30
    ) -> Path:
        """
        Executes the full workflow to generate a reel.
        """
        logger.info(f"Starting reel creation for topic: '{topic}'")
        
        # 1. Generate Script and Keywords
        logger.info("Step 1: Generating script and keywords...")
        llm_response = await self.llm_provider.generate_script_and_keywords(topic, style)
        script = llm_response.script
        keywords = llm_response.search_keywords
        logger.info(f"Generated script: '{script[:50]}...' and keywords: {keywords}")

        # 2. Download Video Clips
        logger.info("Step 2: Downloading video clips...")
        num_clips = max(1, duration_seconds // 5) # Approx. 5 seconds per clip
        video_paths = await self.video_sourcing_provider.download_clips_for_keywords(keywords, num_clips)
        logger.info(f"Downloaded {len(video_paths)} video clips.")

        # Create a unique directory for this reel's assets
        reel_id = topic.lower().replace(" ", "_")[:20]
        reel_assets_path = self.storage_path / reel_id
        reel_assets_path.mkdir(exist_ok=True, parents=True)

        # 3. Generate Voiceover
        logger.info("Step 3: Generating voiceover...")
        voiceover_path = await self.tts_provider.generate_voiceover(
            text=script,
            voice=voice,
            output_path=reel_assets_path / "voiceover.mp3"
        )
        logger.info(f"Generated voiceover at: {voiceover_path}")

        # 4. Generate Captions
        logger.info("Step 4: Generating captions...")
        subtitles = await self.caption_provider.generate_captions(voiceover_path)
        logger.info(f"Generated {len(subtitles)} subtitle segments.")

        # 5. Build Timeline and Render Reel
        logger.info("Step 5: Building timeline and rendering reel...")
        timeline = self._build_timeline(
            video_paths=video_paths, 
            voiceover_path=voiceover_path, 
            subtitles=subtitles,
            output_path=reel_assets_path
        )
        
        final_reel_path = await self.renderer.render(timeline)
        logger.info(f"Reel rendered successfully! Output path: {final_reel_path}")

        return final_reel_path

    def _build_timeline(
        self,
        video_paths: List[Path],
        voiceover_path: Path,
        subtitles: List[Subtitle],
        output_path: Path
    ) -> Timeline:
        """Constructs the Timeline object for the renderer."""
        # Convert provider models to rendering_engine models
        video_clips = [VideoClip(asset=Asset(path=str(p)), duration=5.0) for p in video_paths] # Assuming 5s clips
        
        voiceover = AudioTrack(asset=Asset(path=str(voiceover_path)))
        
        # The caption provider returns Subtitle objects; we need to write them to an SRT file
        # for the renderer.
        srt_path = output_path / "subtitles.srt"
        self.caption_provider.write_srt_file(subtitles, srt_path)
        
        subtitle_track = SubtitleTrack(asset=Asset(path=str(srt_path)))

        video_track = VideoTrack(clips=video_clips)

        return Timeline(
            video_track=video_track,
            voiceover_track=voiceover,
            subtitle_track=subtitle_track,
            output_path=str(output_path / "final_reel.mp4")
        )

