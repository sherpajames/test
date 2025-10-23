"""
Caption generator using OpenAI Whisper API for transcription.
"""
import logging
from pathlib import Path
from typing import Optional, Dict, List
import subprocess
from openai import OpenAI

from config import settings, CAPTION_STYLE
from .utils import ensure_dir, generate_unique_filename, retry_on_failure

logger = logging.getLogger(__name__)


class CaptionGenerator:
    """Generate captions using Whisper API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the caption generator.

        Args:
            api_key: OpenAI API key (uses settings.openai_api_key if not provided)
        """
        self.api_key = api_key or settings.openai_api_key
        if not self.api_key:
            raise ValueError("OpenAI API key is required")

        self.client = OpenAI(api_key=self.api_key)
        self.output_dir = ensure_dir(settings.captions_path)

    def transcribe_audio(
        self,
        audio_path: Path,
        response_format: str = "srt"
    ) -> str:
        """
        Transcribe audio file using Whisper API.

        Args:
            audio_path: Path to audio file
            response_format: Response format (srt, vtt, json, text)

        Returns:
            Transcription text in specified format
        """
        logger.info(f"Transcribing audio: {audio_path}")

        try:
            def transcribe():
                with open(audio_path, 'rb') as audio_file:
                    transcription = self.client.audio.transcriptions.create(
                        model="whisper-1",
                        file=audio_file,
                        response_format=response_format
                    )
                return transcription

            result = retry_on_failure(transcribe, max_retries=3, delay=2.0)

            logger.info("Transcription completed successfully")
            return result

        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            raise

    def generate_srt(
        self,
        audio_path: Path,
        output_filename: Optional[str] = None
    ) -> Dict:
        """
        Generate SRT caption file from audio.

        Args:
            audio_path: Path to audio file
            output_filename: Optional output filename

        Returns:
            Dictionary with SRT file path and caption count
        """
        logger.info("Generating SRT captions")

        # Generate output filename
        if not output_filename:
            output_filename = generate_unique_filename("captions", "srt")

        output_path = self.output_dir / output_filename

        # Transcribe audio to SRT format
        srt_content = self.transcribe_audio(audio_path, response_format="srt")

        # Save SRT file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(srt_content)

        # Count caption segments
        caption_count = srt_content.strip().count('\n\n') + 1

        logger.info(f"SRT file saved: {output_path} ({caption_count} segments)")

        return {
            "srt_path": str(output_path),
            "caption_count": caption_count,
            "format": "srt"
        }

    def burn_captions_to_video(
        self,
        video_path: Path,
        srt_path: Path,
        output_path: Optional[Path] = None,
        style: Optional[Dict] = None
    ) -> Path:
        """
        Burn captions into video using FFmpeg.

        Args:
            video_path: Path to video file
            srt_path: Path to SRT caption file
            output_path: Optional output path
            style: Optional caption style override

        Returns:
            Path to video with burned captions
        """
        logger.info("Burning captions into video")

        if not output_path:
            output_filename = generate_unique_filename("captioned", "mp4")
            output_path = settings.temp_path / output_filename

        # Use default style if not provided
        caption_style = style or CAPTION_STYLE

        # Build subtitle filter
        subtitle_filter = (
            f"subtitles={srt_path}:force_style='"
            f"FontName={caption_style['font']},"
            f"FontSize={caption_style['fontsize']},"
            f"PrimaryColour=&H{self._color_to_ass(caption_style['fontcolor'])},"
            f"BackColour=&H{self._color_to_ass('black')},"
            f"BorderStyle=3,"
            f"Outline=1,"
            f"Shadow=0,"
            f"MarginV=50"
            f"'"
        )

        try:
            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-vf', subtitle_filter,
                '-c:a', 'copy',
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-crf', '23',
                str(output_path),
                '-y'
            ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Captions burned successfully: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Error burning captions: {e.stderr.decode()}")
            raise

    def _color_to_ass(self, color: str) -> str:
        """
        Convert color name or hex to ASS subtitle format.

        Args:
            color: Color name or hex code

        Returns:
            ASS color code
        """
        color_map = {
            'white': 'FFFFFF',
            'black': '000000',
            'red': 'FF0000',
            'blue': '0000FF',
            'green': '00FF00',
            'yellow': 'FFFF00'
        }

        if color.lower() in color_map:
            return color_map[color.lower()]

        # Assume it's a hex code
        color = color.lstrip('#')
        # Convert RGB to BGR for ASS format
        if len(color) == 6:
            r, g, b = color[0:2], color[2:4], color[4:6]
            return f"{b}{g}{r}"

        return 'FFFFFF'  # Default to white

    def create_simple_srt_from_text(
        self,
        text: str,
        duration: float,
        output_filename: Optional[str] = None,
        words_per_segment: int = 8
    ) -> Dict:
        """
        Create a simple SRT file from text (without Whisper API).
        Useful for creating captions from the original script.

        Args:
            text: Script text
            duration: Total duration in seconds
            output_filename: Optional output filename
            words_per_segment: Number of words per caption segment

        Returns:
            Dictionary with SRT file path
        """
        logger.info("Creating simple SRT from text")

        if not output_filename:
            output_filename = generate_unique_filename("simple_captions", "srt")

        output_path = self.output_dir / output_filename

        # Split text into words
        words = text.split()
        total_words = len(words)

        # Create segments
        segments = []
        for i in range(0, total_words, words_per_segment):
            segment_words = words[i:i + words_per_segment]
            segments.append(' '.join(segment_words))

        # Calculate timing for each segment
        time_per_segment = duration / len(segments)

        # Generate SRT content
        srt_lines = []
        for i, segment in enumerate(segments):
            start_time = i * time_per_segment
            end_time = (i + 1) * time_per_segment

            srt_lines.append(str(i + 1))
            srt_lines.append(
                f"{self._format_timestamp(start_time)} --> "
                f"{self._format_timestamp(end_time)}"
            )
            srt_lines.append(segment)
            srt_lines.append("")  # Empty line between segments

        srt_content = '\n'.join(srt_lines)

        # Save SRT file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(srt_content)

        logger.info(f"Simple SRT file created: {output_path} ({len(segments)} segments)")

        return {
            "srt_path": str(output_path),
            "caption_count": len(segments),
            "format": "srt"
        }

    def _format_timestamp(self, seconds: float) -> str:
        """
        Format seconds to SRT timestamp format (HH:MM:SS,mmm).

        Args:
            seconds: Time in seconds

        Returns:
            Formatted timestamp
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def estimate_cost(self, audio_duration_minutes: float) -> float:
        """
        Estimate the cost of transcription.
        Whisper API pricing: $0.006 per minute.

        Args:
            audio_duration_minutes: Audio duration in minutes

        Returns:
            Estimated cost in USD
        """
        cost_per_minute = 0.006
        return audio_duration_minutes * cost_per_minute


def generate_captions(
    audio_path: Path,
    output_filename: Optional[str] = None
) -> Dict:
    """
    Convenience function to generate captions.

    Args:
        audio_path: Path to audio file
        output_filename: Optional output filename

    Returns:
        Dictionary with caption file info
    """
    generator = CaptionGenerator()
    return generator.generate_srt(audio_path, output_filename)


if __name__ == "__main__":
    # Test
    print("Testing CaptionGenerator...")

    try:
        generator = CaptionGenerator()
        print("✓ CaptionGenerator initialized")

        # Test simple SRT creation
        test_text = """
        Is your AC struggling to keep up this summer? We can help.
        ABC Heating and Cooling offers same-day service with certified technicians.
        Call us today for a free estimate.
        """

        result = generator.create_simple_srt_from_text(
            text=test_text.strip(),
            duration=15.0,
            words_per_segment=6
        )

        print(f"\n✓ Simple SRT created:")
        print(f"  Path: {result['srt_path']}")
        print(f"  Segments: {result['caption_count']}")

        # Read and display the SRT file
        with open(result['srt_path'], 'r') as f:
            content = f.read()
            print(f"\n  Content:\n{content[:200]}...")

        # Estimate cost for real transcription
        audio_duration_minutes = 1.0
        cost = generator.estimate_cost(audio_duration_minutes)
        print(f"\n  Estimated cost for {audio_duration_minutes} min audio: ${cost:.4f}")

    except Exception as e:
        print(f"✗ Error: {e}")
