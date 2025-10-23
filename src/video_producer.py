"""
Main video producer orchestrator - coordinates all components to create finished videos.
"""
import logging
from pathlib import Path
from typing import Dict, Optional, List
import json

from config import settings
from .voiceover_generator import VoiceoverGenerator
from .stock_footage_manager import StockFootageManager
from .video_editor import VideoEditor
from .caption_generator import CaptionGenerator
from .brand_overlay import BrandOverlay
from .utils import (
    ensure_dir,
    generate_unique_filename,
    clean_temp_files,
    ProgressTracker,
    load_json_file,
    save_json_file
)

logger = logging.getLogger(__name__)


class VideoProducer:
    """Main orchestrator for video production pipeline."""

    def __init__(self):
        """Initialize the video producer."""
        logger.info("Initializing VideoProducer...")

        self.voiceover_gen = VoiceoverGenerator()
        self.footage_manager = StockFootageManager()
        self.video_editor = VideoEditor()
        self.caption_gen = CaptionGenerator()
        self.brand_overlay = BrandOverlay()

        # Load video templates
        templates_path = settings.project_root / "config" / "video_templates.json"
        self.templates = load_json_file(templates_path)

        logger.info("VideoProducer initialized successfully")

    def create_video(
        self,
        script: str,
        client_config: Dict,
        video_config: Optional[Dict] = None
    ) -> Dict:
        """
        Create a complete branded video from a script.

        Args:
            script: Video script text
            client_config: Client configuration with:
                - business_name: Business name
                - industry: Industry type (hvac, plumbing, electrical, medspa)
                - logo_path: Path to logo (optional)
                - brand_colors: List of brand colors (optional)
            video_config: Video configuration with:
                - title: Video title
                - type: Video type (educational, promotional, etc.)
                - duration_target: Target duration in seconds
                - voice: Voice profile name
                - music: Music file path (optional)
                - add_captions: Whether to burn captions (default: True)
                - num_clips: Number of stock clips to use (default: 5)

        Returns:
            Dictionary with video metadata and file paths
        """
        # Default video config
        video_config = video_config or {}
        video_type = video_config.get('type', 'educational')
        template = self.templates.get(video_type, self.templates['educational'])

        # Set up progress tracker
        total_steps = 9
        progress = ProgressTracker(total_steps)

        try:
            # STEP 1: Generate voiceover
            progress.update("Generating voiceover from script")

            voice = video_config.get('voice', template.get('voice_tone', 'professional_female'))
            voiceover_result = self.voiceover_gen.generate(
                text=script,
                voice=voice
            )
            voiceover_path = Path(voiceover_result['audio_path'])
            audio_duration = voiceover_result['duration']

            logger.info(f"Voiceover duration: {audio_duration:.2f}s")

            # STEP 2: Get stock footage
            progress.update("Downloading relevant stock footage")

            industry = client_config.get('industry')
            num_clips = video_config.get('num_clips', 5)

            clips = self.footage_manager.get_footage_for_script(
                script=script,
                industry=industry,
                num_clips=num_clips,
                min_duration=5.0
            )

            if not clips:
                raise ValueError("Failed to download stock footage")

            logger.info(f"Downloaded {len(clips)} video clips")

            # STEP 3: Create base video (concatenate and trim clips)
            progress.update("Creating base video from clips")

            base_video = self.video_editor.create_final_video(
                clips=clips,
                voiceover_path=voiceover_path,
                duration=audio_duration,
                music_path=Path(video_config['music']) if video_config.get('music') else None
            )

            logger.info(f"Base video created: {base_video}")

            # STEP 4: Generate captions
            progress.update("Generating captions")

            add_captions = video_config.get('add_captions', True)
            caption_result = None

            if add_captions:
                # Use simple caption generation from script (more reliable)
                # For production, you can use Whisper API for more accurate timing
                caption_result = self.caption_gen.create_simple_srt_from_text(
                    text=script,
                    duration=audio_duration,
                    words_per_segment=8
                )
                logger.info(f"Captions created: {caption_result['srt_path']}")

            # STEP 5: Burn captions into video (if requested)
            current_video = base_video

            if add_captions and caption_result:
                progress.update("Burning captions into video")

                current_video = self.caption_gen.burn_captions_to_video(
                    video_path=current_video,
                    srt_path=Path(caption_result['srt_path'])
                )
                logger.info(f"Captions burned: {current_video}")
            else:
                progress.update("Skipping caption burning")

            # STEP 6: Add branding (logo + lower-third)
            progress.update("Adding brand overlays")

            branded_video = self.brand_overlay.add_full_branding(
                video_path=current_video,
                client_config=client_config
            )

            logger.info(f"Branding added: {branded_video}")

            # STEP 7: Move to final location
            progress.update("Finalizing video")

            final_filename = video_config.get('output_filename')
            if not final_filename:
                title_slug = video_config.get('title', 'video').lower().replace(' ', '_')
                final_filename = f"{title_slug}_{generate_unique_filename('', 'mp4')}"

            final_path = settings.videos_path / final_filename

            # Copy to final location
            import shutil
            shutil.copy2(branded_video, final_path)

            logger.info(f"Final video: {final_path}")

            # STEP 8: Generate metadata
            progress.update("Generating metadata")

            metadata = {
                "video_path": str(final_path),
                "title": video_config.get('title', 'Untitled'),
                "duration": audio_duration,
                "script": script,
                "client": {
                    "business_name": client_config.get('business_name'),
                    "industry": client_config.get('industry')
                },
                "production": {
                    "voice": voice,
                    "voice_name": voiceover_result.get('voice_name'),
                    "num_clips": len(clips),
                    "has_captions": add_captions,
                    "has_branding": True,
                    "video_type": video_type
                },
                "files": {
                    "voiceover": str(voiceover_path),
                    "captions": caption_result['srt_path'] if caption_result else None,
                    "clips_used": [str(c) for c in clips]
                }
            }

            # Save metadata
            metadata_filename = final_path.stem + "_metadata.json"
            metadata_path = settings.videos_path / metadata_filename
            save_json_file(metadata, metadata_path)

            # STEP 9: Cleanup temp files
            progress.update("Cleaning up temporary files")

            # Keep the final video and important assets
            # clean_temp_files(settings.temp_path, keep_patterns=['final_*'])

            progress.complete()

            logger.info("Video production completed successfully!")
            logger.info(f"Output: {final_path}")

            return metadata

        except Exception as e:
            logger.error(f"Error during video production: {e}")
            raise

    def create_batch(
        self,
        scripts: List[Dict],
        client_config: Dict,
        video_config_template: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Create multiple videos in batch.

        Args:
            scripts: List of script dictionaries with 'text' and optional 'title'
            client_config: Client configuration
            video_config_template: Template video config

        Returns:
            List of metadata dictionaries for created videos
        """
        logger.info(f"Starting batch production of {len(scripts)} videos")

        results = []

        for i, script_data in enumerate(scripts, 1):
            logger.info(f"\n=== Processing video {i}/{len(scripts)} ===")

            # Merge configs
            video_config = video_config_template.copy() if video_config_template else {}
            video_config['title'] = script_data.get('title', f'Video {i}')

            try:
                metadata = self.create_video(
                    script=script_data['text'],
                    client_config=client_config,
                    video_config=video_config
                )
                results.append(metadata)

                logger.info(f"✓ Video {i} completed: {metadata['video_path']}")

            except Exception as e:
                logger.error(f"✗ Video {i} failed: {e}")
                results.append({
                    "error": str(e),
                    "script": script_data
                })

        logger.info(f"\nBatch production completed: {len(results)} videos processed")
        return results

    def estimate_cost(
        self,
        script: str,
        num_clips: int = 5
    ) -> Dict[str, float]:
        """
        Estimate the cost of producing a video.

        Args:
            script: Video script
            num_clips: Number of stock clips

        Returns:
            Cost breakdown dictionary
        """
        char_count = len(script)
        word_count = len(script.split())

        # Voiceover cost (ElevenLabs)
        voiceover_cost = self.voiceover_gen.estimate_cost(char_count)

        # Whisper transcription cost (if using real transcription)
        estimated_duration = word_count / 150 * 60  # seconds
        transcription_cost = self.caption_gen.estimate_cost(estimated_duration / 60)

        # Pexels is free, but Storyblocks would cost ~$0.50 per clip
        stock_footage_cost = 0.0  # Using free Pexels

        # Total cost
        total_cost = voiceover_cost + transcription_cost + stock_footage_cost

        return {
            "voiceover": voiceover_cost,
            "transcription": transcription_cost,
            "stock_footage": stock_footage_cost,
            "total": total_cost,
            "estimated_duration": estimated_duration
        }


def create_video(
    script: str,
    client_config: Dict,
    video_config: Optional[Dict] = None
) -> Dict:
    """
    Convenience function to create a video.

    Args:
        script: Video script
        client_config: Client configuration
        video_config: Video configuration

    Returns:
        Video metadata dictionary
    """
    producer = VideoProducer()
    return producer.create_video(script, client_config, video_config)


if __name__ == "__main__":
    # Test
    print("Testing VideoProducer...\n")

    # Example configuration
    test_script = """
    Is your AC struggling to keep up this summer? We can help.
    ABC Heating & Cooling offers same-day service with certified technicians.
    Call us today for a free estimate and stay cool all season long.
    """

    client_config = {
        "business_name": "ABC Heating & Cooling",
        "industry": "hvac",
        "brand_colors": ["#FF6B35", "#004E89"]
    }

    video_config = {
        "title": "Summer AC Service",
        "type": "promotional",
        "voice": "professional_male",
        "add_captions": True,
        "num_clips": 3
    }

    try:
        producer = VideoProducer()
        print("✓ VideoProducer initialized\n")

        # Estimate cost
        cost = producer.estimate_cost(test_script, num_clips=3)
        print("Cost estimate:")
        print(f"  Voiceover: ${cost['voiceover']:.4f}")
        print(f"  Transcription: ${cost['transcription']:.4f}")
        print(f"  Stock footage: ${cost['stock_footage']:.4f}")
        print(f"  Total: ${cost['total']:.4f}")
        print(f"  Estimated duration: {cost['estimated_duration']:.1f}s\n")

        # Uncomment to actually create a video:
        # print("Creating video...")
        # metadata = producer.create_video(test_script, client_config, video_config)
        # print(f"\n✓ Video created: {metadata['video_path']}")
        # print(f"  Duration: {metadata['duration']:.2f}s")

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
