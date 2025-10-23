"""
Video Production Pipeline - Main Package

A fully automated video production pipeline that creates professional
marketing videos from scripts using AI voiceover, stock footage, and
automated editing.
"""

__version__ = "1.0.0"
__author__ = "Video Engine Team"

from .video_producer import VideoProducer, create_video
from .voiceover_generator import VoiceoverGenerator, generate_voiceover
from .stock_footage_manager import StockFootageManager, get_stock_footage
from .video_editor import VideoEditor
from .caption_generator import CaptionGenerator, generate_captions
from .brand_overlay import BrandOverlay, add_branding

__all__ = [
    "VideoProducer",
    "create_video",
    "VoiceoverGenerator",
    "generate_voiceover",
    "StockFootageManager",
    "get_stock_footage",
    "VideoEditor",
    "CaptionGenerator",
    "generate_captions",
    "BrandOverlay",
    "add_branding"
]
