"""
Configuration settings for the video production pipeline.
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False
    )

    # API Keys
    elevenlabs_api_key: str = ""
    openai_api_key: str = ""
    pexels_api_key: str = ""
    storyblocks_api_key: Optional[str] = None

    # Voice Settings
    default_voice_id: str = "21m00Tcm4TlvDq8ikWAM"  # Rachel

    # Video Settings
    default_video_width: int = 1920
    default_video_height: int = 1080
    default_fps: int = 30
    default_bitrate: str = "5000k"

    # Audio Settings
    music_volume: float = 0.15
    voiceover_volume: float = 1.0

    # Paths
    output_dir: str = "output"
    assets_dir: str = "assets"
    temp_dir: str = "output/temp"

    @property
    def project_root(self) -> Path:
        """Get the project root directory."""
        return Path(__file__).parent.parent

    @property
    def output_path(self) -> Path:
        """Get the output directory path."""
        return self.project_root / self.output_dir

    @property
    def assets_path(self) -> Path:
        """Get the assets directory path."""
        return self.project_root / self.assets_dir

    @property
    def temp_path(self) -> Path:
        """Get the temp directory path."""
        return self.project_root / self.temp_dir

    @property
    def videos_path(self) -> Path:
        """Get the videos output directory path."""
        return self.output_path / "videos"

    @property
    def audio_path(self) -> Path:
        """Get the audio output directory path."""
        return self.output_path / "audio"

    @property
    def captions_path(self) -> Path:
        """Get the captions output directory path."""
        return self.output_path / "captions"


# Voice configurations
VOICE_PROFILES = {
    "professional_male": {
        "voice_id": "TxGEqnHWrfWFTfGW9XjX",  # Josh
        "name": "Josh",
        "description": "Professional male voice, clear and authoritative"
    },
    "professional_female": {
        "voice_id": "21m00Tcm4TlvDq8ikWAM",  # Rachel
        "name": "Rachel",
        "description": "Professional female voice, warm and trustworthy"
    },
    "calm_male": {
        "voice_id": "ErXwobaYiN019PkySvjV",  # Antoni
        "name": "Antoni",
        "description": "Calm male voice, soothing and reassuring"
    },
    "friendly_female": {
        "voice_id": "MF3mGyEYCl7XYWbV9V6O",  # Elli
        "name": "Elli",
        "description": "Friendly female voice, energetic and engaging"
    }
}

# Video codec settings
VIDEO_CODEC_SETTINGS = {
    "codec": "libx264",
    "preset": "medium",
    "crf": 23,
    "pix_fmt": "yuv420p",
    "audio_codec": "aac",
    "audio_bitrate": "192k"
}

# Caption styling
CAPTION_STYLE = {
    "font": "Arial",
    "fontsize": 24,
    "fontcolor": "white",
    "box": 1,
    "boxcolor": "black@0.5",
    "boxborderw": 5,
    "x": "(w-text_w)/2",  # Center horizontally
    "y": "h-th-50"  # 50 pixels from bottom
}

# Transition effects
TRANSITION_EFFECTS = {
    "fade": {
        "duration": 0.5,
        "type": "fade"
    },
    "dissolve": {
        "duration": 0.8,
        "type": "xfade",
        "transition": "dissolve"
    },
    "slideright": {
        "duration": 0.6,
        "type": "xfade",
        "transition": "slideright"
    }
}

# Brand overlay positions
OVERLAY_POSITIONS = {
    "top_right": {
        "x": "W-w-20",
        "y": "20"
    },
    "top_left": {
        "x": "20",
        "y": "20"
    },
    "bottom_right": {
        "x": "W-w-20",
        "y": "H-h-20"
    },
    "bottom_left": {
        "x": "20",
        "y": "H-h-20"
    }
}

# Industry-specific keywords for stock footage
INDUSTRY_KEYWORDS = {
    "hvac": [
        "air conditioning", "hvac technician", "thermostat", "hvac repair",
        "home comfort", "air conditioner", "heating system", "maintenance",
        "technician working", "residential home"
    ],
    "plumbing": [
        "plumber", "plumbing", "pipes", "wrench", "faucet", "water",
        "bathroom", "sink", "repair", "plumber working"
    ],
    "electrical": [
        "electrician", "electrical", "wiring", "light switch", "circuit breaker",
        "home electrical", "technician", "safety", "installation"
    ],
    "medspa": [
        "spa", "skincare", "beauty treatment", "facial", "relaxation",
        "wellness", "luxury spa", "cosmetic", "rejuvenation", "beauty"
    ]
}


# Create settings instance
settings = Settings()
