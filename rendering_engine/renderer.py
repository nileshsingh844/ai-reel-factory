import logging
import asyncio
from pathlib import Path
from typing import List, Optional

from .models import Timeline

logger = logging.getLogger(__name__)

class FFmpegCommandBuilder:
    """
    Builds a complex FFmpeg command from a Timeline object.
    This class is responsible for creating the filter graph.
    """
    def __init__(self, timeline: Timeline):
        self.timeline = timeline
        self.inputs: List[str] = []
        self.filters: List[str] = []
        self.stream_mappings: List[str] = []
        # Calculate total duration from the longest of video or audio
        self.total_duration = 0

    def build(self) -> List[str]:
        """Constructs and returns the full FFmpeg command as a list of arguments."""
        self._add_inputs()
        self._build_video_chain()
        self._build_audio_chain()
        
        # This must come after video chain to know the final video stream name
        self._build_subtitle_filter()

        filter_complex = ";".join(self.filters)
        
        command = [
            "ffmpeg", "-y",
            *self.inputs,
            "-filter_complex", filter_complex,
            *self.stream_mappings,
            "-t", str(self.total_duration),
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-c:a", "aac", "-b:a", "192k",
            "-r", "30", # Standard 30 fps
            self.timeline.output_path
        ]
        logger.info(f"Generated FFmpeg command: {' '.join(command)}")
        return command

    def _add_inputs(self):
        for clip in self.timeline.video_clips:
            self.inputs.extend(["-i", clip.path])
        for track in self.timeline.audio_tracks:
            self.inputs.extend(["-i", track.path])

    def _build_video_chain(self):
        """Builds the video processing part of the filter graph."""
        num_clips = len(self.timeline.video_clips)
        if num_clips == 0:
            return

        clip_streams = []
        for i in range(num_clips):
            stream_name = f"v{i}"
            # Crop to 9:16, then scale to 1080x1920
            self.filters.append(
                f"[{i}:v]crop=ih*9/16:ih,scale=1080:1920,setsar=1[v{i}]"
            )
            clip_streams.append(f"[{stream_name}]")
        
        # Concatenate all processed clips
        self.filters.append(
            f"{''.join(clip_streams)}concat=n={num_clips}:v=1:a=0[concatenated_v]"
        )

    def _build_audio_chain(self):
        """Builds the audio mixing part of the filter graph."""
        num_video_clips = len(self.timeline.video_clips)
        num_audio_tracks = len(self.timeline.audio_tracks)
        
        if num_audio_tracks == 0:
            return # No audio to process
        
        audio_streams = [f"[{num_video_clips + i}:a]" for i in range(num_audio_tracks)]
        
        # If there's more than one audio track, mix them.
        if len(audio_streams) > 1:
            self.filters.append(f"{''.join(audio_streams)}amix=inputs={len(audio_streams)}[audio_out]")
            self.stream_mappings.extend(["-map", "[audio_out]"])
        else: # Otherwise, just use the single audio track
            self.stream_mappings.extend(["-map", f"{num_video_clips}:a"])
        
        # A simple way to get duration: use the first audio track's duration.
        # A better method would be to get it from ffprobe.
        # For now, we rely on the voiceover's length.
        # This part requires a tool to get media duration. For now, we will set a default.
        self.total_duration = 30 # Fallback duration

    def _build_subtitle_filter(self):
        """Adds the subtitle burn-in filter."""
        if self.timeline.subtitles:
            # We need to generate the SRT file path first. This logic is in the pipeline.
            # Here we assume the timeline contains a path to the SRT file.
            # Let's find the subtitle file path. This is a bit of a hack.
            # The proper way is a dedicated field in the Timeline model.
            subtitle_file = next((s.path for s in self.timeline.subtitles if hasattr(s, 'path') and s.path), None)
            
            if self.timeline.subtitle_track and self.timeline.subtitle_track.asset.path:
                 subtitle_path = self.timeline.subtitle_track.asset.path
                 escaped_path = subtitle_path.replace('\\', '/').replace(':', '\\:')
                 self.filters.append(f"[concatenated_v]subtitles={escaped_path}[video_out]")
                 self.stream_mappings.extend(["-map", "[video_out]"])
            else:
                self.stream_mappings.extend(["-map", "[concatenated_v]"]) # Map video if no subs
        else:
            self.stream_mappings.extend(["-map", "[concatenated_v]"])


class Renderer:
    """
    Executes the FFmpeg command to render a timeline.
    """
    async def render(self, timeline: Timeline) -> Optional[Path]:
        """
        Renders the given timeline.
        Returns the output Path on success, None on failure.
        """
        builder = FFmpegCommandBuilder(timeline)
        command = builder.build()
        
        logger.info("Starting FFmpeg render process...")
        process = await asyncio.create_subprocess_exec(
            *command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        _, stderr = await process.communicate()
        
        if process.returncode != 0:
            logger.error("FFmpeg rendering failed!")
            logger.error(f"Return Code: {process.returncode}")
            # The stderr from ffmpeg is often very verbose, but useful for debugging
            logger.error(f"FFmpeg STDERR:\n{stderr.decode(errors='ignore')}")
            return None
        
        output_path = Path(timeline.output_path)
        logger.info(f"FFmpeg rendering successful. Output: {output_path}")
        return output_path
