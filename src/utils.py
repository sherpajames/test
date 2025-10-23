"""
Utility functions for the video production pipeline.
"""
import os
import json
import logging
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import hashlib
import time


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def ensure_dir(path: Path) -> Path:
    """
    Ensure a directory exists, create if it doesn't.

    Args:
        path: Path to directory

    Returns:
        Path object
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_file_hash(file_path: Path) -> str:
    """
    Generate MD5 hash of a file.

    Args:
        file_path: Path to file

    Returns:
        MD5 hash string
    """
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def generate_unique_filename(prefix: str, extension: str) -> str:
    """
    Generate a unique filename with timestamp.

    Args:
        prefix: Filename prefix
        extension: File extension (without dot)

    Returns:
        Unique filename
    """
    timestamp = int(time.time() * 1000)
    return f"{prefix}_{timestamp}.{extension}"


def get_video_duration(video_path: Path) -> float:
    """
    Get the duration of a video file in seconds using ffprobe.

    Args:
        video_path: Path to video file

    Returns:
        Duration in seconds
    """
    try:
        result = subprocess.run(
            [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(video_path)
            ],
            capture_output=True,
            text=True,
            check=True
        )
        return float(result.stdout.strip())
    except Exception as e:
        logger.error(f"Error getting video duration: {e}")
        return 0.0


def get_audio_duration(audio_path: Path) -> float:
    """
    Get the duration of an audio file in seconds using ffprobe.

    Args:
        audio_path: Path to audio file

    Returns:
        Duration in seconds
    """
    try:
        result = subprocess.run(
            [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(audio_path)
            ],
            capture_output=True,
            text=True,
            check=True
        )
        return float(result.stdout.strip())
    except Exception as e:
        logger.error(f"Error getting audio duration: {e}")
        return 0.0


def estimate_words_duration(word_count: int, wpm: int = 150) -> float:
    """
    Estimate the duration of speech based on word count.

    Args:
        word_count: Number of words
        wpm: Words per minute (default: 150)

    Returns:
        Estimated duration in seconds
    """
    return (word_count / wpm) * 60


def clean_temp_files(temp_dir: Path, keep_patterns: Optional[List[str]] = None) -> int:
    """
    Clean temporary files from a directory.

    Args:
        temp_dir: Path to temp directory
        keep_patterns: List of filename patterns to keep (e.g., ['*.mp4'])

    Returns:
        Number of files deleted
    """
    if not temp_dir.exists():
        return 0

    keep_patterns = keep_patterns or []
    deleted_count = 0

    for file_path in temp_dir.iterdir():
        if file_path.is_file():
            # Check if file matches any keep pattern
            should_keep = any(
                file_path.match(pattern) for pattern in keep_patterns
            )

            if not should_keep:
                try:
                    file_path.unlink()
                    deleted_count += 1
                    logger.debug(f"Deleted temp file: {file_path}")
                except Exception as e:
                    logger.warning(f"Failed to delete {file_path}: {e}")

    logger.info(f"Cleaned {deleted_count} temporary files")
    return deleted_count


def load_json_file(file_path: Path) -> Dict:
    """
    Load and parse a JSON file.

    Args:
        file_path: Path to JSON file

    Returns:
        Parsed JSON data
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Error loading JSON file {file_path}: {e}")
        return {}


def save_json_file(data: Dict, file_path: Path) -> bool:
    """
    Save data to a JSON file.

    Args:
        data: Data to save
        file_path: Path to save to

    Returns:
        True if successful
    """
    try:
        ensure_dir(file_path.parent)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        logger.error(f"Error saving JSON file {file_path}: {e}")
        return False


def check_ffmpeg_installed() -> bool:
    """
    Check if FFmpeg is installed and accessible.

    Returns:
        True if FFmpeg is installed
    """
    try:
        subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.error("FFmpeg is not installed or not in PATH")
        return False


def extract_keywords_from_text(text: str, max_keywords: int = 10) -> List[str]:
    """
    Extract keywords from text for stock footage search.
    Simple implementation using common words and nouns.

    Args:
        text: Input text
        max_keywords: Maximum number of keywords to return

    Returns:
        List of keywords
    """
    # Remove common stop words
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'can', 'your', 'our', 'their', 'his', 'her',
        'this', 'that', 'these', 'those', 'we', 'you', 'they', 'it'
    }

    # Convert to lowercase and split into words
    words = text.lower().split()

    # Filter out stop words and short words
    keywords = [
        word.strip('.,!?;:')
        for word in words
        if word.strip('.,!?;:') not in stop_words and len(word) > 3
    ]

    # Count frequency
    word_freq = {}
    for word in keywords:
        word_freq[word] = word_freq.get(word, 0) + 1

    # Sort by frequency and return top keywords
    sorted_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [word for word, _ in sorted_keywords[:max_keywords]]


def format_time(seconds: float) -> str:
    """
    Format seconds into MM:SS format.

    Args:
        seconds: Time in seconds

    Returns:
        Formatted time string
    """
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"


def validate_hex_color(color: str) -> bool:
    """
    Validate a hex color code.

    Args:
        color: Hex color code (e.g., '#FF6B35' or 'FF6B35')

    Returns:
        True if valid hex color
    """
    color = color.lstrip('#')
    return len(color) == 6 and all(c in '0123456789ABCDEFabcdef' for c in color)


def retry_on_failure(func, max_retries: int = 3, delay: float = 1.0):
    """
    Retry a function on failure with exponential backoff.

    Args:
        func: Function to retry
        max_retries: Maximum number of retries
        delay: Initial delay between retries in seconds

    Returns:
        Function result or raises last exception
    """
    last_exception = None

    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            last_exception = e
            if attempt < max_retries - 1:
                wait_time = delay * (2 ** attempt)
                logger.warning(
                    f"Attempt {attempt + 1} failed: {e}. "
                    f"Retrying in {wait_time:.1f}s..."
                )
                time.sleep(wait_time)

    raise last_exception


class ProgressTracker:
    """Simple progress tracker for video generation."""

    def __init__(self, total_steps: int):
        self.total_steps = total_steps
        self.current_step = 0
        self.start_time = time.time()

    def update(self, step_name: str):
        """Update progress with step name."""
        self.current_step += 1
        elapsed = time.time() - self.start_time
        progress = (self.current_step / self.total_steps) * 100

        logger.info(
            f"[{self.current_step}/{self.total_steps}] {step_name} "
            f"({progress:.1f}% - {elapsed:.1f}s elapsed)"
        )

    def complete(self):
        """Mark progress as complete."""
        total_time = time.time() - self.start_time
        logger.info(f"Completed in {total_time:.1f}s")
