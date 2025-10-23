"""
Voiceover generator using ElevenLabs API.
"""
import logging
from pathlib import Path
from typing import Optional, Dict
from elevenlabs import ElevenLabs, Voice, VoiceSettings

from config import settings, VOICE_PROFILES
from .utils import ensure_dir, generate_unique_filename, get_audio_duration, retry_on_failure

logger = logging.getLogger(__name__)


class VoiceoverGenerator:
    """Generate voiceovers using ElevenLabs API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the voiceover generator.

        Args:
            api_key: ElevenLabs API key (uses settings.elevenlabs_api_key if not provided)
        """
        self.api_key = api_key or settings.elevenlabs_api_key
        if not self.api_key:
            raise ValueError("ElevenLabs API key is required")

        self.client = ElevenLabs(api_key=self.api_key)
        self.output_dir = ensure_dir(settings.audio_path)

    def generate(
        self,
        text: str,
        voice: str = "professional_female",
        output_filename: Optional[str] = None,
        model: str = "eleven_multilingual_v2"
    ) -> Dict:
        """
        Generate voiceover from text.

        Args:
            text: Script text to convert to speech
            voice: Voice profile name (from VOICE_PROFILES)
            output_filename: Optional custom output filename
            model: ElevenLabs model to use

        Returns:
            Dictionary with audio file path and duration
        """
        logger.info(f"Generating voiceover with voice: {voice}")

        # Get voice configuration
        voice_config = VOICE_PROFILES.get(voice)
        if not voice_config:
            logger.warning(f"Voice profile '{voice}' not found, using default")
            voice = "professional_female"
            voice_config = VOICE_PROFILES[voice]

        voice_id = voice_config["voice_id"]

        # Generate output filename
        if not output_filename:
            output_filename = generate_unique_filename("voiceover", "mp3")

        output_path = self.output_dir / output_filename

        try:
            # Generate audio using retry mechanism
            def generate_audio():
                logger.info(f"Calling ElevenLabs API for voice: {voice_config['name']}")
                audio_generator = self.client.text_to_speech.convert(
                    voice_id=voice_id,
                    text=text,
                    model_id=model,
                    voice_settings=VoiceSettings(
                        stability=0.5,
                        similarity_boost=0.75,
                        style=0.0,
                        use_speaker_boost=True
                    )
                )

                # Write audio to file
                with open(output_path, 'wb') as f:
                    for chunk in audio_generator:
                        f.write(chunk)

                logger.info(f"Voiceover saved to: {output_path}")

            # Execute with retry logic
            retry_on_failure(generate_audio, max_retries=3, delay=2.0)

            # Get audio duration
            duration = get_audio_duration(output_path)

            result = {
                "audio_path": str(output_path),
                "duration": duration,
                "voice": voice,
                "voice_name": voice_config["name"],
                "text_length": len(text),
                "word_count": len(text.split())
            }

            logger.info(f"Voiceover generated successfully (duration: {duration:.2f}s)")
            return result

        except Exception as e:
            logger.error(f"Error generating voiceover: {e}")
            raise

    def list_available_voices(self) -> Dict[str, Dict]:
        """
        Get list of available voice profiles.

        Returns:
            Dictionary of voice profiles
        """
        return VOICE_PROFILES

    def estimate_cost(self, character_count: int) -> float:
        """
        Estimate the cost of generating voiceover.
        ElevenLabs typically charges per character.

        Args:
            character_count: Number of characters in text

        Returns:
            Estimated cost in USD
        """
        # ElevenLabs pricing (approximate):
        # Free tier: 10,000 characters/month
        # Creator: $5/month for 30,000 characters (~$0.00017 per char)
        # Pro: $22/month for 100,000 characters (~$0.00022 per char)

        # Using Creator tier pricing
        cost_per_char = 0.00017
        return character_count * cost_per_char

    def test_connection(self) -> bool:
        """
        Test the ElevenLabs API connection.

        Returns:
            True if connection successful
        """
        try:
            # Try to get user info to verify API key
            user = self.client.user.get()
            logger.info(f"ElevenLabs API connection successful")
            logger.info(f"Subscription: {user.subscription.tier if user.subscription else 'Free'}")
            return True
        except Exception as e:
            logger.error(f"ElevenLabs API connection failed: {e}")
            return False


def generate_voiceover(
    text: str,
    voice: str = "professional_female",
    output_filename: Optional[str] = None
) -> Dict:
    """
    Convenience function to generate voiceover.

    Args:
        text: Script text
        voice: Voice profile name
        output_filename: Optional output filename

    Returns:
        Dictionary with audio file path and metadata
    """
    generator = VoiceoverGenerator()
    return generator.generate(text, voice, output_filename)


if __name__ == "__main__":
    # Test script
    test_script = """
    Is your AC struggling to keep up this summer? We can help.
    ABC Heating & Cooling offers same-day service with certified technicians.
    Call us today for a free estimate.
    """

    print("Testing VoiceoverGenerator...")
    print(f"Script: {test_script.strip()}")
    print(f"Character count: {len(test_script)}")

    try:
        generator = VoiceoverGenerator()
        print("\nTesting API connection...")
        if generator.test_connection():
            print("✓ API connection successful")

            print("\nAvailable voices:")
            for name, config in generator.list_available_voices().items():
                print(f"  - {name}: {config['description']}")

            print("\nEstimated cost:", f"${generator.estimate_cost(len(test_script)):.4f}")

            # Uncomment to actually generate audio:
            # print("\nGenerating voiceover...")
            # result = generator.generate(test_script, voice="professional_male")
            # print(f"✓ Generated: {result['audio_path']}")
            # print(f"  Duration: {result['duration']:.2f}s")

    except Exception as e:
        print(f"✗ Error: {e}")
