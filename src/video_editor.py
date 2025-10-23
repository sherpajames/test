"""
Video editor using FFmpeg for compositing, transitions, and effects.
"""
import logging
import subprocess
from pathlib import Path
from typing import List, Optional, Dict
import tempfile

from config import settings, VIDEO_CODEC_SETTINGS, TRANSITION_EFFECTS
from .utils import (
    ensure_dir,
    generate_unique_filename,
    get_video_duration,
    get_audio_duration,
    check_ffmpeg_installed
)

logger = logging.getLogger(__name__)


class VideoEditor:
    """FFmpeg-based video editor for compositing and effects."""

    def __init__(self):
        """Initialize the video editor."""
        if not check_ffmpeg_installed():
            raise RuntimeError("FFmpeg is not installed")

        self.output_dir = ensure_dir(settings.videos_path)
        self.temp_dir = ensure_dir(settings.temp_path)

    def concatenate_clips(
        self,
        clip_paths: List[Path],
        output_path: Optional[Path] = None,
        transition: str = "fade"
    ) -> Path:
        """
        Concatenate multiple video clips with transitions.

        Args:
            clip_paths: List of paths to video clips
            output_path: Optional output path
            transition: Transition type (fade, dissolve, cut)

        Returns:
            Path to concatenated video
        """
        if not clip_paths:
            raise ValueError("No clips provided")

        logger.info(f"Concatenating {len(clip_paths)} clips with '{transition}' transitions")

        if not output_path:
            output_filename = generate_unique_filename("concatenated", "mp4")
            output_path = self.temp_dir / output_filename

        # If only one clip, just copy it
        if len(clip_paths) == 1:
            logger.info("Only one clip, copying directly")
            subprocess.run(
                ['ffmpeg', '-i', str(clip_paths[0]), '-c', 'copy', str(output_path), '-y'],
                check=True,
                capture_output=True
            )
            return output_path

        # Create concat file for FFmpeg
        concat_file = self.temp_dir / "concat_list.txt"
        with open(concat_file, 'w') as f:
            for clip_path in clip_paths:
                f.write(f"file '{clip_path.absolute()}'\n")

        try:
            if transition == "cut":
                # Simple concatenation without transitions
                cmd = [
                    'ffmpeg',
                    '-f', 'concat',
                    '-safe', '0',
                    '-i', str(concat_file),
                    '-c', 'copy',
                    str(output_path),
                    '-y'
                ]
            else:
                # Concatenation with re-encoding (needed for transitions)
                cmd = [
                    'ffmpeg',
                    '-f', 'concat',
                    '-safe', '0',
                    '-i', str(concat_file),
                    '-c:v', VIDEO_CODEC_SETTINGS['codec'],
                    '-preset', VIDEO_CODEC_SETTINGS['preset'],
                    '-crf', str(VIDEO_CODEC_SETTINGS['crf']),
                    '-pix_fmt', VIDEO_CODEC_SETTINGS['pix_fmt'],
                    str(output_path),
                    '-y'
                ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Clips concatenated successfully: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Error concatenating clips: {e.stderr.decode()}")
            raise
        finally:
            # Clean up concat file
            if concat_file.exists():
                concat_file.unlink()

    def trim_clips_to_duration(
        self,
        clip_paths: List[Path],
        target_duration: float
    ) -> List[Path]:
        """
        Trim clips to fit a target duration.

        Args:
            clip_paths: List of video clip paths
            target_duration: Target total duration in seconds

        Returns:
            List of trimmed clip paths
        """
        logger.info(f"Trimming {len(clip_paths)} clips to {target_duration}s total")

        trimmed_clips = []
        duration_per_clip = target_duration / len(clip_paths)

        for i, clip_path in enumerate(clip_paths):
            clip_duration = get_video_duration(clip_path)

            if clip_duration <= duration_per_clip:
                # Clip is shorter than needed, use as is
                trimmed_clips.append(clip_path)
                logger.debug(f"Clip {i+1}: Using full duration ({clip_duration:.1f}s)")
            else:
                # Trim clip to duration_per_clip
                output_filename = f"trimmed_{i}_{generate_unique_filename('clip', 'mp4')}"
                output_path = self.temp_dir / output_filename

                cmd = [
                    'ffmpeg',
                    '-i', str(clip_path),
                    '-t', str(duration_per_clip),
                    '-c:v', VIDEO_CODEC_SETTINGS['codec'],
                    '-preset', VIDEO_CODEC_SETTINGS['preset'],
                    '-crf', str(VIDEO_CODEC_SETTINGS['crf']),
                    '-c:a', 'copy',
                    str(output_path),
                    '-y'
                ]

                try:
                    subprocess.run(cmd, check=True, capture_output=True)
                    trimmed_clips.append(output_path)
                    logger.debug(f"Clip {i+1}: Trimmed to {duration_per_clip:.1f}s")
                except subprocess.CalledProcessError as e:
                    logger.error(f"Error trimming clip {i+1}: {e.stderr.decode()}")
                    trimmed_clips.append(clip_path)  # Use original if trimming fails

        return trimmed_clips

    def add_audio(
        self,
        video_path: Path,
        audio_path: Path,
        music_path: Optional[Path] = None,
        music_volume: float = 0.15,
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Add voiceover and optional background music to video.

        Args:
            video_path: Path to video file
            audio_path: Path to voiceover audio
            music_path: Optional path to background music
            music_volume: Background music volume (0.0-1.0)
            output_path: Optional output path

        Returns:
            Path to video with audio
        """
        logger.info("Adding audio to video")

        if not output_path:
            output_filename = generate_unique_filename("with_audio", "mp4")
            output_path = self.temp_dir / output_filename

        try:
            if music_path and music_path.exists():
                # Mix voiceover and background music
                logger.info(f"Mixing voiceover with background music (volume: {music_volume})")

                cmd = [
                    'ffmpeg',
                    '-i', str(video_path),
                    '-i', str(audio_path),
                    '-i', str(music_path),
                    '-filter_complex',
                    f'[2:a]volume={music_volume}[music];[1:a][music]amix=inputs=2:duration=shortest[audio]',
                    '-map', '0:v',
                    '-map', '[audio]',
                    '-c:v', 'copy',
                    '-c:a', VIDEO_CODEC_SETTINGS['audio_codec'],
                    '-b:a', VIDEO_CODEC_SETTINGS['audio_bitrate'],
                    '-shortest',
                    str(output_path),
                    '-y'
                ]
            else:
                # Just add voiceover
                logger.info("Adding voiceover only")

                cmd = [
                    'ffmpeg',
                    '-i', str(video_path),
                    '-i', str(audio_path),
                    '-c:v', 'copy',
                    '-c:a', VIDEO_CODEC_SETTINGS['audio_codec'],
                    '-b:a', VIDEO_CODEC_SETTINGS['audio_bitrate'],
                    '-map', '0:v:0',
                    '-map', '1:a:0',
                    '-shortest',
                    str(output_path),
                    '-y'
                ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Audio added successfully: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Error adding audio: {e.stderr.decode()}")
            raise

    def add_text_overlay(
        self,
        video_path: Path,
        text: str,
        position: str = "bottom",
        font_size: int = 36,
        font_color: str = "white",
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Add text overlay to video.

        Args:
            video_path: Path to video file
            text: Text to overlay
            position: Position (top, bottom, center)
            font_size: Font size
            font_color: Font color
            output_path: Optional output path

        Returns:
            Path to video with text overlay
        """
        logger.info(f"Adding text overlay: {text[:30]}...")

        if not output_path:
            output_filename = generate_unique_filename("with_text", "mp4")
            output_path = self.temp_dir / output_filename

        # Position mapping
        position_map = {
            "top": "(w-text_w)/2:50",
            "bottom": "(w-text_w)/2:h-th-50",
            "center": "(w-text_w)/2:(h-text_h)/2"
        }

        y_pos = position_map.get(position, position_map["bottom"])

        # Escape special characters in text
        text_escaped = text.replace("'", "'\\\\\\''").replace(":", "\\:")

        try:
            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-vf',
                f"drawtext=text='{text_escaped}':fontcolor={font_color}:fontsize={font_size}:box=1:boxcolor=black@0.5:boxborderw=5:x={y_pos.split(':')[0]}:y={y_pos.split(':')[1]}",
                '-c:a', 'copy',
                '-c:v', VIDEO_CODEC_SETTINGS['codec'],
                '-preset', VIDEO_CODEC_SETTINGS['preset'],
                str(output_path),
                '-y'
            ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Text overlay added successfully: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Error adding text overlay: {e.stderr.decode()}")
            raise

    def resize_and_scale(
        self,
        video_path: Path,
        width: int = 1920,
        height: int = 1080,
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Resize and scale video to specific dimensions.

        Args:
            video_path: Path to video file
            width: Target width
            height: Target height
            output_path: Optional output path

        Returns:
            Path to resized video
        """
        logger.info(f"Resizing video to {width}x{height}")

        if not output_path:
            output_filename = generate_unique_filename("resized", "mp4")
            output_path = self.temp_dir / output_filename

        try:
            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-vf', f'scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2',
                '-c:v', VIDEO_CODEC_SETTINGS['codec'],
                '-preset', VIDEO_CODEC_SETTINGS['preset'],
                '-crf', str(VIDEO_CODEC_SETTINGS['crf']),
                '-c:a', 'copy',
                str(output_path),
                '-y'
            ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Video resized successfully: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Error resizing video: {e.stderr.decode()}")
            raise

    def create_final_video(
        self,
        clips: List[Path],
        voiceover_path: Path,
        duration: float,
        music_path: Optional[Path] = None,
        output_filename: Optional[str] = None
    ) -> Path:
        """
        Create final video from clips and audio.

        Args:
            clips: List of video clip paths
            voiceover_path: Path to voiceover audio
            duration: Target video duration
            music_path: Optional background music path
            output_filename: Optional output filename

        Returns:
            Path to final video
        """
        logger.info("Creating final video...")

        # Trim clips to match duration
        trimmed_clips = self.trim_clips_to_duration(clips, duration)

        # Concatenate clips
        concatenated = self.concatenate_clips(trimmed_clips)

        # Add audio
        if not output_filename:
            output_filename = generate_unique_filename("final_video", "mp4")

        output_path = self.output_dir / output_filename

        final_video = self.add_audio(
            concatenated,
            voiceover_path,
            music_path,
            music_volume=settings.music_volume,
            output_path=output_path
        )

        logger.info(f"Final video created: {final_video}")
        return final_video


if __name__ == "__main__":
    # Test
    print("Testing VideoEditor...")

    if check_ffmpeg_installed():
        print("✓ FFmpeg is installed")

        editor = VideoEditor()
        print(f"✓ VideoEditor initialized")
        print(f"  Output dir: {editor.output_dir}")
        print(f"  Temp dir: {editor.temp_dir}")
    else:
        print("✗ FFmpeg is not installed")
