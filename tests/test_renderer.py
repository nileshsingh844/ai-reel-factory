import pytest

from rendering_engine.models import (
    Timeline, VideoTrack, AudioTrack, SubtitleTrack, VideoClip, Asset, ZoomPanEffect
)
from rendering_engine.renderer import FFmpegCommandBuilder

@pytest.fixture
def sample_timeline(tmp_path) -> Timeline:
    """Provides a sample timeline for testing."""
    # Create dummy asset files
    (tmp_path / "video1.mp4").touch()
    (tmp_path / "video2.mp4").touch()
    (tmp_path / "voice.mp3").touch()
    (tmp_path / "music.mp3").touch()
    (tmp_path / "subs.srt").touch()

    return Timeline(
        video_track=VideoTrack(
            clips=[
                VideoClip(
                    asset=Asset(path=str(tmp_path / "video1.mp4")),
                    duration=5,
                    effects=[ZoomPanEffect()]
                ),
                VideoClip(
                    asset=Asset(path=str(tmp_path / "video2.mp4")),
                    duration=5
                ),
            ]
        ),
        voiceover_track=AudioTrack(
            asset=Asset(path=str(tmp_path / "voice.mp3")),
            volume=1.5
        ),
        music_track=AudioTrack(
            asset=Asset(path=str(tmp_path / "music.mp3")),
            volume=0.2
        ),
        subtitle_track=SubtitleTrack(
            asset=Asset(path=str(tmp_path / "subs.srt"))
        ),
        output_path=str(tmp_path / "output.mp4")
    )

def test_command_builder_inputs(sample_timeline: Timeline):
    """Tests that all input files are correctly added to the command."""
    builder = FFmpegCommandBuilder(sample_timeline)
    command = builder.build()
    
    assert "-i" in command
    assert sample_timeline.video_track.clips[0].asset.path in command
    assert sample_timeline.video_track.clips[1].asset.path in command
    assert sample_timeline.voiceover_track.asset.path in command
    assert sample_timeline.music_track.asset.path in command

def test_command_builder_video_chain(sample_timeline: Timeline):
    """Tests the construction of the video filter graph."""
    builder = FFmpegCommandBuilder(sample_timeline)
    builder.build() # Build the command to populate filters
    
    filter_str = ";".join(builder.filters)
    
    # Check for scaling and cropping of both clips
    assert "[0:v]crop=ih*9/16:ih,scale=1080:1920[v0_scaled]" in filter_str
    assert "[1:v]crop=ih*9/16:ih,scale=1080:1920[v1_scaled]" in filter_str
    # Check for zoompan on the first clip
    assert "[v0_scaled]zoompan" in filter_str
    # Check for concatenation
    assert "[v0_final][v1_scaled]concat=n=2:v=1:a=0[concatenated_v]" in filter_str

def test_command_builder_audio_chain(sample_timeline: Timeline):
    """Tests the construction of the audio mixing filter graph."""
    builder = FFmpegCommandBuilder(sample_timeline)
    builder.build()
    
    filter_str = ";".join(builder.filters)
    
    # Check for volume adjustments
    assert "[2:a]volume=1.5[vo_adjusted]" in filter_str
    assert "[3:a]volume=0.2[music_adjusted]" in filter_str
    # Check for mixing
    assert "[vo_adjusted][music_adjusted]amix=inputs=2:duration=first[audio_out]" in filter_str

def test_command_builder_subtitles(sample_timeline: Timeline):
    """Tests the inclusion of the subtitle burn-in filter."""
    builder = FFmpegCommandBuilder(sample_timeline)
    builder.build()
    
    filter_str = ";".join(builder.filters)
    
    # Path escaping is important for FFmpeg filters
    escaped_path = sample_timeline.subtitle_track.asset.path.replace('\\', '/').replace(':', '\\:')
    assert f"[concatenated_v]subtitles={escaped_path}[video_out]" in filter_str
