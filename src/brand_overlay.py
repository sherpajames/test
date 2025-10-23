"""
Brand overlay system for adding logos and branded elements to videos.
"""
import logging
import subprocess
from pathlib import Path
from typing import Optional, Dict, Tuple
from PIL import Image, ImageDraw, ImageFont

from config import settings, OVERLAY_POSITIONS, VIDEO_CODEC_SETTINGS
from .utils import ensure_dir, generate_unique_filename, validate_hex_color

logger = logging.getLogger(__name__)


class BrandOverlay:
    """Add branded overlays to videos."""

    def __init__(self):
        """Initialize the brand overlay system."""
        self.temp_dir = ensure_dir(settings.temp_path)
        self.assets_dir = ensure_dir(settings.assets_path)

    def add_logo(
        self,
        video_path: Path,
        logo_path: Path,
        position: str = "bottom_right",
        scale: float = 0.15,
        opacity: float = 0.8,
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Add logo overlay to video.

        Args:
            video_path: Path to video file
            logo_path: Path to logo image (PNG with transparency recommended)
            position: Position (top_right, top_left, bottom_right, bottom_left)
            scale: Logo scale relative to video width (0.0-1.0)
            opacity: Logo opacity (0.0-1.0)
            output_path: Optional output path

        Returns:
            Path to video with logo overlay
        """
        logger.info(f"Adding logo overlay at {position}")

        if not logo_path.exists():
            logger.error(f"Logo file not found: {logo_path}")
            raise FileNotFoundError(f"Logo not found: {logo_path}")

        if not output_path:
            output_filename = generate_unique_filename("with_logo", "mp4")
            output_path = self.temp_dir / output_filename

        # Get overlay position
        pos_config = OVERLAY_POSITIONS.get(position, OVERLAY_POSITIONS["bottom_right"])

        try:
            # Build FFmpeg overlay filter
            # Scale logo and set position
            overlay_filter = (
                f"[1:v]format=rgba,colorchannelmixer=aa={opacity}[logo];"
                f"[0:v][logo]overlay={pos_config['x']}:{pos_config['y']}"
            )

            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-i', str(logo_path),
                '-filter_complex', overlay_filter,
                '-c:a', 'copy',
                '-c:v', VIDEO_CODEC_SETTINGS['codec'],
                '-preset', VIDEO_CODEC_SETTINGS['preset'],
                '-crf', str(VIDEO_CODEC_SETTINGS['crf']),
                str(output_path),
                '-y'
            ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Logo overlay added successfully: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Error adding logo overlay: {e.stderr.decode()}")
            raise

    def create_lower_third(
        self,
        business_name: str,
        brand_color: str = "#FF6B35",
        width: int = 600,
        height: int = 80,
        output_filename: Optional[str] = None
    ) -> Path:
        """
        Create a lower-third graphic with business name.

        Args:
            business_name: Business name text
            brand_color: Brand color (hex code)
            width: Lower-third width
            height: Lower-third height
            output_filename: Optional output filename

        Returns:
            Path to lower-third image
        """
        logger.info(f"Creating lower-third for: {business_name}")

        if not output_filename:
            output_filename = generate_unique_filename("lower_third", "png")

        output_path = self.temp_dir / output_filename

        # Validate brand color
        if not validate_hex_color(brand_color):
            logger.warning(f"Invalid hex color: {brand_color}, using default")
            brand_color = "#FF6B35"

        # Create image
        img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Convert hex color to RGB
        brand_color = brand_color.lstrip('#')
        r = int(brand_color[0:2], 16)
        g = int(brand_color[2:4], 16)
        b = int(brand_color[4:6], 16)

        # Draw semi-transparent background bar
        draw.rectangle(
            [(0, 0), (width, height)],
            fill=(r, g, b, 200)
        )

        # Try to use a nice font, fallback to default
        try:
            # Try to find Arial or similar
            font_size = int(height * 0.5)
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
        except Exception:
            logger.warning("Could not load custom font, using default")
            font = ImageFont.load_default()

        # Draw business name
        # Get text bounding box for centering
        bbox = draw.textbbox((0, 0), business_name, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        text_x = (width - text_width) // 2
        text_y = (height - text_height) // 2

        # Draw text with shadow
        shadow_offset = 2
        draw.text(
            (text_x + shadow_offset, text_y + shadow_offset),
            business_name,
            font=font,
            fill=(0, 0, 0, 180)
        )
        draw.text(
            (text_x, text_y),
            business_name,
            font=font,
            fill=(255, 255, 255, 255)
        )

        # Save image
        img.save(output_path)
        logger.info(f"Lower-third created: {output_path}")

        return output_path

    def add_lower_third(
        self,
        video_path: Path,
        business_name: str,
        brand_color: str = "#FF6B35",
        duration: Optional[float] = None,
        start_time: float = 2.0,
        display_duration: float = 5.0,
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Add lower-third overlay to video.

        Args:
            video_path: Path to video file
            business_name: Business name
            brand_color: Brand color (hex code)
            duration: Video duration (auto-detected if None)
            start_time: When to show lower-third (seconds)
            display_duration: How long to show lower-third (seconds)
            output_path: Optional output path

        Returns:
            Path to video with lower-third
        """
        logger.info(f"Adding lower-third for: {business_name}")

        # Create lower-third graphic
        lower_third_path = self.create_lower_third(business_name, brand_color)

        if not output_path:
            output_filename = generate_unique_filename("with_lower_third", "mp4")
            output_path = self.temp_dir / output_filename

        # Calculate end time
        end_time = start_time + display_duration

        try:
            # Build FFmpeg overlay filter with timing
            overlay_filter = (
                f"[1:v]format=rgba[lt];"
                f"[0:v][lt]overlay=(W-w)/2:H-h-50:enable='between(t,{start_time},{end_time})'"
            )

            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-i', str(lower_third_path),
                '-filter_complex', overlay_filter,
                '-c:a', 'copy',
                '-c:v', VIDEO_CODEC_SETTINGS['codec'],
                '-preset', VIDEO_CODEC_SETTINGS['preset'],
                '-crf', str(VIDEO_CODEC_SETTINGS['crf']),
                str(output_path),
                '-y'
            ]

            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Lower-third added successfully: {output_path}")
            return output_path

        except subprocess.CalledProcessError as e:
            logger.error(f"Error adding lower-third: {e.stderr.decode()}")
            raise

    def add_full_branding(
        self,
        video_path: Path,
        client_config: Dict,
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Add complete branding (logo + lower-third) to video.

        Args:
            video_path: Path to video file
            client_config: Client configuration dictionary with:
                - business_name: Business name
                - logo_path: Path to logo (optional)
                - brand_colors: List of brand colors (optional)
            output_path: Optional output path

        Returns:
            Path to fully branded video
        """
        logger.info(f"Adding full branding for: {client_config.get('business_name')}")

        current_video = video_path

        # Add logo if provided
        if 'logo_path' in client_config:
            logo_path = Path(client_config['logo_path'])
            if logo_path.exists():
                current_video = self.add_logo(
                    current_video,
                    logo_path,
                    position=client_config.get('logo_position', 'bottom_right'),
                    scale=client_config.get('logo_scale', 0.15),
                    opacity=client_config.get('logo_opacity', 0.8)
                )
            else:
                logger.warning(f"Logo file not found: {logo_path}")

        # Add lower-third
        brand_color = "#FF6B35"  # Default
        if 'brand_colors' in client_config and client_config['brand_colors']:
            brand_color = client_config['brand_colors'][0]

        current_video = self.add_lower_third(
            current_video,
            client_config['business_name'],
            brand_color=brand_color,
            start_time=client_config.get('lower_third_start', 2.0),
            display_duration=client_config.get('lower_third_duration', 5.0),
            output_path=output_path
        )

        logger.info(f"Full branding added: {current_video}")
        return current_video


def add_branding(
    video_path: Path,
    client_config: Dict,
    output_path: Optional[Path] = None
) -> Path:
    """
    Convenience function to add branding to video.

    Args:
        video_path: Path to video file
        client_config: Client configuration
        output_path: Optional output path

    Returns:
        Path to branded video
    """
    overlay = BrandOverlay()
    return overlay.add_full_branding(video_path, client_config, output_path)


if __name__ == "__main__":
    # Test
    print("Testing BrandOverlay...")

    overlay = BrandOverlay()
    print("✓ BrandOverlay initialized")

    # Test lower-third creation
    test_config = {
        "business_name": "ABC Heating & Cooling",
        "brand_colors": ["#FF6B35", "#004E89"]
    }

    lower_third_path = overlay.create_lower_third(
        test_config["business_name"],
        test_config["brand_colors"][0]
    )

    print(f"\n✓ Lower-third created: {lower_third_path}")
    print(f"  Size: {lower_third_path.stat().st_size / 1024:.1f}KB")
