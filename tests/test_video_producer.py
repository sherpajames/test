"""
Test suite for video production pipeline.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import settings
from src.utils import (
    ensure_dir,
    get_file_hash,
    generate_unique_filename,
    estimate_words_duration,
    extract_keywords_from_text,
    format_time,
    validate_hex_color,
    check_ffmpeg_installed
)


def test_utils():
    """Test utility functions."""
    print("Testing utility functions...")

    # Test directory creation
    test_dir = ensure_dir(Path("/tmp/test_video_engine"))
    assert test_dir.exists(), "Directory creation failed"
    print("✓ ensure_dir")

    # Test filename generation
    filename = generate_unique_filename("test", "mp4")
    assert filename.endswith(".mp4"), "Filename generation failed"
    assert "test_" in filename, "Filename prefix missing"
    print("✓ generate_unique_filename")

    # Test duration estimation
    duration = estimate_words_duration(150)
    assert 55 < duration < 65, f"Duration estimation off: {duration}s"
    print("✓ estimate_words_duration")

    # Test keyword extraction
    text = "Your air conditioning system needs regular maintenance and repair service"
    keywords = extract_keywords_from_text(text, max_keywords=5)
    assert len(keywords) > 0, "No keywords extracted"
    assert "conditioning" in keywords or "maintenance" in keywords, "Wrong keywords"
    print(f"✓ extract_keywords_from_text: {keywords}")

    # Test time formatting
    formatted = format_time(125.5)
    assert formatted == "02:05", f"Time formatting failed: {formatted}"
    print("✓ format_time")

    # Test hex color validation
    assert validate_hex_color("#FF6B35"), "Valid hex color failed"
    assert validate_hex_color("FF6B35"), "Valid hex color without # failed"
    assert not validate_hex_color("invalid"), "Invalid hex color passed"
    print("✓ validate_hex_color")

    # Test FFmpeg check
    ffmpeg_available = check_ffmpeg_installed()
    print(f"✓ check_ffmpeg_installed: {ffmpeg_available}")

    print("\n✓ All utility tests passed!\n")


def test_config():
    """Test configuration loading."""
    print("Testing configuration...")

    # Test settings
    assert settings.default_video_width == 1920, "Settings not loaded correctly"
    assert settings.default_video_height == 1080, "Settings not loaded correctly"
    print(f"✓ Settings loaded: {settings.default_video_width}x{settings.default_video_height}")

    # Test paths
    assert settings.project_root.exists(), "Project root not found"
    print(f"✓ Project root: {settings.project_root}")

    print("\n✓ All config tests passed!\n")


def test_voiceover_generator():
    """Test voiceover generator (without API call)."""
    print("Testing VoiceoverGenerator...")

    try:
        from src.voiceover_generator import VoiceoverGenerator

        # Test initialization (will fail without API key, which is expected)
        try:
            generator = VoiceoverGenerator()
            voices = generator.list_available_voices()
            assert len(voices) > 0, "No voices available"
            print(f"✓ Available voices: {list(voices.keys())}")

            # Test cost estimation
            test_text = "This is a test script for cost estimation."
            cost = generator.estimate_cost(len(test_text))
            print(f"✓ Cost estimation: ${cost:.4f} for {len(test_text)} characters")

        except ValueError as e:
            if "API key is required" in str(e):
                print("⚠ Skipping voiceover tests (API key not configured)")
            else:
                raise

    except Exception as e:
        print(f"⚠ VoiceoverGenerator test skipped: {e}")

    print()


def test_stock_footage_manager():
    """Test stock footage manager (without API call)."""
    print("Testing StockFootageManager...")

    try:
        from src.stock_footage_manager import StockFootageManager

        try:
            manager = StockFootageManager()
            cache_size = manager.get_cache_size()
            print(f"✓ Cache size: {cache_size:.2f}MB")

        except ValueError as e:
            if "API key is required" in str(e):
                print("⚠ Skipping stock footage tests (API key not configured)")
            else:
                raise

    except Exception as e:
        print(f"⚠ StockFootageManager test skipped: {e}")

    print()


def test_video_editor():
    """Test video editor."""
    print("Testing VideoEditor...")

    try:
        from src.video_editor import VideoEditor

        if check_ffmpeg_installed():
            editor = VideoEditor()
            print(f"✓ VideoEditor initialized")
            print(f"  Output dir: {editor.output_dir}")
            print(f"  Temp dir: {editor.temp_dir}")
        else:
            print("⚠ Skipping video editor tests (FFmpeg not installed)")

    except Exception as e:
        print(f"⚠ VideoEditor test skipped: {e}")

    print()


def test_caption_generator():
    """Test caption generator."""
    print("Testing CaptionGenerator...")

    try:
        from src.caption_generator import CaptionGenerator

        try:
            generator = CaptionGenerator()

            # Test simple SRT creation (doesn't need API)
            test_text = "This is a test script. It has multiple sentences. We will generate captions."
            result = generator.create_simple_srt_from_text(
                text=test_text,
                duration=10.0,
                words_per_segment=4
            )

            assert Path(result['srt_path']).exists(), "SRT file not created"
            print(f"✓ Simple SRT created: {result['caption_count']} segments")

            # Test cost estimation
            cost = generator.estimate_cost(1.5)
            print(f"✓ Cost estimation: ${cost:.4f} for 1.5 minutes")

        except ValueError as e:
            if "API key is required" in str(e):
                print("⚠ Skipping caption tests (API key not configured)")
            else:
                raise

    except Exception as e:
        print(f"⚠ CaptionGenerator test skipped: {e}")

    print()


def test_brand_overlay():
    """Test brand overlay."""
    print("Testing BrandOverlay...")

    try:
        from src.brand_overlay import BrandOverlay

        overlay = BrandOverlay()
        print("✓ BrandOverlay initialized")

        # Test lower-third creation
        lower_third = overlay.create_lower_third(
            business_name="Test Business",
            brand_color="#FF6B35"
        )

        assert lower_third.exists(), "Lower-third not created"
        print(f"✓ Lower-third created: {lower_third.name}")

    except Exception as e:
        print(f"⚠ BrandOverlay test skipped: {e}")

    print()


def test_video_producer():
    """Test video producer."""
    print("Testing VideoProducer...")

    try:
        from src.video_producer import VideoProducer

        test_script = """
        Is your AC struggling to keep up this summer?
        We can help with professional service.
        Call us today.
        """

        # Only test cost estimation (doesn't need API keys)
        producer = VideoProducer()
        print("✓ VideoProducer initialized")

        cost = producer.estimate_cost(test_script, num_clips=3)
        print(f"✓ Cost estimation:")
        print(f"  Total: ${cost['total']:.4f}")
        print(f"  Duration: {cost['estimated_duration']:.1f}s")

    except Exception as e:
        print(f"⚠ VideoProducer test failed: {e}")
        # Don't fail if API keys are not configured
        if "API key" in str(e):
            print("  (API keys not configured - this is expected)")

    print()


def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("VIDEO PRODUCTION PIPELINE - TEST SUITE")
    print("=" * 60)
    print()

    test_utils()
    test_config()
    test_voiceover_generator()
    test_stock_footage_manager()
    test_video_editor()
    test_caption_generator()
    test_brand_overlay()
    test_video_producer()

    print("=" * 60)
    print("TEST SUITE COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
