"""Configuration package for video production pipeline."""

from .settings import (
    settings,
    Settings,
    VOICE_PROFILES,
    VIDEO_CODEC_SETTINGS,
    CAPTION_STYLE,
    TRANSITION_EFFECTS,
    OVERLAY_POSITIONS,
    INDUSTRY_KEYWORDS
)

__all__ = [
    "settings",
    "Settings",
    "VOICE_PROFILES",
    "VIDEO_CODEC_SETTINGS",
    "CAPTION_STYLE",
    "TRANSITION_EFFECTS",
    "OVERLAY_POSITIONS",
    "INDUSTRY_KEYWORDS"
]
