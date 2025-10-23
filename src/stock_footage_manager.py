"""
Stock footage manager for downloading and caching video clips from Pexels.
"""
import logging
import requests
from pathlib import Path
from typing import List, Dict, Optional
import json
import hashlib

from config import settings, INDUSTRY_KEYWORDS
from .utils import ensure_dir, get_video_duration, retry_on_failure, extract_keywords_from_text

logger = logging.getLogger(__name__)


class StockFootageManager:
    """Manage stock footage from Pexels API."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the stock footage manager.

        Args:
            api_key: Pexels API key (uses settings.pexels_api_key if not provided)
        """
        self.api_key = api_key or settings.pexels_api_key
        if not self.api_key:
            raise ValueError("Pexels API key is required")

        self.base_url = "https://api.pexels.com/videos"
        self.headers = {"Authorization": self.api_key}

        # Cache directory for downloaded videos
        self.cache_dir = ensure_dir(settings.assets_path / "stock_cache")
        self.cache_index_file = self.cache_dir / "cache_index.json"
        self.cache_index = self._load_cache_index()

    def _load_cache_index(self) -> Dict:
        """Load the cache index file."""
        if self.cache_index_file.exists():
            try:
                with open(self.cache_index_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Error loading cache index: {e}")
                return {}
        return {}

    def _save_cache_index(self):
        """Save the cache index file."""
        try:
            with open(self.cache_index_file, 'w') as f:
                json.dump(self.cache_index, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving cache index: {e}")

    def _get_cache_key(self, query: str) -> str:
        """Generate cache key from query."""
        return hashlib.md5(query.lower().encode()).hexdigest()

    def search_videos(
        self,
        query: str,
        per_page: int = 10,
        orientation: str = "landscape",
        size: str = "medium"
    ) -> List[Dict]:
        """
        Search for videos on Pexels.

        Args:
            query: Search query
            per_page: Number of results per page (max 80)
            orientation: Video orientation (landscape, portrait, square)
            size: Video size (large, medium, small)

        Returns:
            List of video metadata dictionaries
        """
        logger.info(f"Searching Pexels for: {query}")

        params = {
            "query": query,
            "per_page": min(per_page, 80),
            "orientation": orientation,
            "size": size
        }

        try:
            def make_request():
                response = requests.get(
                    f"{self.base_url}/search",
                    headers=self.headers,
                    params=params,
                    timeout=30
                )
                response.raise_for_status()
                return response.json()

            data = retry_on_failure(make_request, max_retries=3, delay=2.0)

            videos = data.get("videos", [])
            logger.info(f"Found {len(videos)} videos for query: {query}")

            return videos

        except Exception as e:
            logger.error(f"Error searching Pexels: {e}")
            return []

    def download_video(
        self,
        video_data: Dict,
        quality: str = "hd"
    ) -> Optional[Path]:
        """
        Download a video from Pexels.

        Args:
            video_data: Video metadata from Pexels API
            quality: Video quality (hd, sd)

        Returns:
            Path to downloaded video file or None if failed
        """
        video_id = video_data.get("id")
        if not video_id:
            logger.error("No video ID in video data")
            return None

        # Check cache first
        cache_key = f"video_{video_id}"
        if cache_key in self.cache_index:
            cached_path = Path(self.cache_index[cache_key])
            if cached_path.exists():
                logger.info(f"Using cached video: {cached_path}")
                return cached_path

        # Find the video file URL
        video_files = video_data.get("video_files", [])
        video_url = None

        # Try to find HD quality first
        for vf in video_files:
            if quality == "hd" and vf.get("quality") == "hd":
                if vf.get("width", 0) >= 1920:  # Prefer 1080p or higher
                    video_url = vf.get("link")
                    break

        # Fallback to any HD quality
        if not video_url:
            for vf in video_files:
                if vf.get("quality") == "hd":
                    video_url = vf.get("link")
                    break

        # Fallback to SD if no HD available
        if not video_url and quality == "hd":
            logger.warning("HD quality not available, falling back to SD")
            for vf in video_files:
                if vf.get("quality") == "sd":
                    video_url = vf.get("link")
                    break

        if not video_url:
            logger.error(f"No suitable video file found for video ID: {video_id}")
            return None

        # Download the video
        output_filename = f"pexels_{video_id}.mp4"
        output_path = self.cache_dir / output_filename

        try:
            logger.info(f"Downloading video {video_id}...")

            def download():
                response = requests.get(video_url, stream=True, timeout=60)
                response.raise_for_status()

                # Download with progress
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0

                with open(output_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)

                if total_size > 0:
                    logger.info(f"Downloaded {downloaded / (1024*1024):.1f}MB")

            retry_on_failure(download, max_retries=3, delay=2.0)

            # Update cache index
            self.cache_index[cache_key] = str(output_path)
            self._save_cache_index()

            logger.info(f"Video saved to: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Error downloading video: {e}")
            if output_path.exists():
                output_path.unlink()  # Clean up partial download
            return None

    def get_footage_for_script(
        self,
        script: str,
        industry: Optional[str] = None,
        num_clips: int = 5,
        min_duration: float = 5.0
    ) -> List[Path]:
        """
        Get relevant stock footage for a script.

        Args:
            script: Video script text
            industry: Industry type (hvac, plumbing, electrical, medspa)
            num_clips: Number of clips to retrieve
            min_duration: Minimum clip duration in seconds

        Returns:
            List of paths to downloaded video clips
        """
        logger.info(f"Getting footage for {industry or 'generic'} script")

        # Extract keywords from script
        script_keywords = extract_keywords_from_text(script, max_keywords=5)

        # Add industry-specific keywords
        if industry and industry in INDUSTRY_KEYWORDS:
            industry_keywords = INDUSTRY_KEYWORDS[industry][:3]
            all_keywords = script_keywords + industry_keywords
        else:
            all_keywords = script_keywords

        logger.info(f"Search keywords: {all_keywords}")

        downloaded_clips = []

        # Search for videos with each keyword
        for keyword in all_keywords:
            if len(downloaded_clips) >= num_clips:
                break

            videos = self.search_videos(keyword, per_page=5)

            for video_data in videos:
                if len(downloaded_clips) >= num_clips:
                    break

                # Check video duration
                duration = video_data.get("duration", 0)
                if duration < min_duration:
                    logger.debug(f"Skipping video {video_data.get('id')} - too short ({duration}s)")
                    continue

                # Download video
                video_path = self.download_video(video_data)
                if video_path:
                    downloaded_clips.append(video_path)
                    logger.info(f"Added clip {len(downloaded_clips)}/{num_clips}: {video_path.name}")

        if len(downloaded_clips) < num_clips:
            logger.warning(f"Only found {len(downloaded_clips)} clips, requested {num_clips}")

        return downloaded_clips

    def clear_cache(self) -> int:
        """
        Clear the video cache.

        Returns:
            Number of files deleted
        """
        deleted = 0
        for file_path in self.cache_dir.iterdir():
            if file_path.is_file() and file_path.suffix == '.mp4':
                try:
                    file_path.unlink()
                    deleted += 1
                except Exception as e:
                    logger.warning(f"Failed to delete {file_path}: {e}")

        # Clear cache index
        self.cache_index = {}
        self._save_cache_index()

        logger.info(f"Cleared {deleted} cached videos")
        return deleted

    def get_cache_size(self) -> float:
        """
        Get total size of cached videos in MB.

        Returns:
            Cache size in megabytes
        """
        total_size = 0
        for file_path in self.cache_dir.iterdir():
            if file_path.is_file():
                total_size += file_path.stat().st_size

        return total_size / (1024 * 1024)


def get_stock_footage(
    script: str,
    industry: Optional[str] = None,
    num_clips: int = 5
) -> List[Path]:
    """
    Convenience function to get stock footage.

    Args:
        script: Video script
        industry: Industry type
        num_clips: Number of clips

    Returns:
        List of video clip paths
    """
    manager = StockFootageManager()
    return manager.get_footage_for_script(script, industry, num_clips)


if __name__ == "__main__":
    # Test script
    test_script = """
    Is your AC struggling to keep up this summer? We can help.
    ABC Heating & Cooling offers same-day service with certified technicians.
    Call us today for a free estimate.
    """

    print("Testing StockFootageManager...")
    print(f"Script: {test_script.strip()}\n")

    try:
        manager = StockFootageManager()

        print("Searching for HVAC-related footage...")
        clips = manager.get_footage_for_script(
            script=test_script,
            industry="hvac",
            num_clips=3
        )

        print(f"\nFound {len(clips)} clips:")
        for i, clip_path in enumerate(clips, 1):
            duration = get_video_duration(clip_path)
            size_mb = clip_path.stat().st_size / (1024 * 1024)
            print(f"  {i}. {clip_path.name}")
            print(f"     Duration: {duration:.1f}s, Size: {size_mb:.1f}MB")

        print(f"\nCache size: {manager.get_cache_size():.1f}MB")

    except Exception as e:
        print(f"✗ Error: {e}")
