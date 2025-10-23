# Automated Video Production Pipeline

A fully automated video production system that generates professional marketing videos from text scripts. Built for trades businesses (HVAC, plumbing, electrical) and med spas to produce 50-100 high-quality videos per month at scale.

## Features

- **AI Voiceover**: Professional text-to-speech using ElevenLabs API
- **Stock Footage**: Automatic relevant video clip sourcing from Pexels
- **Auto Captions**: Whisper-powered transcription and caption generation
- **Brand Overlays**: Logo and lower-third graphics with custom colors
- **Background Music**: Automatic audio mixing with adjustable volumes
- **Batch Processing**: Create multiple videos in one run
- **Cost Effective**: $0.50-2.00 per video
- **Fast Generation**: 2-5 minutes per video

## Tech Stack

- **Python 3.8+**
- **ElevenLabs** - AI voiceover generation
- **OpenAI Whisper** - Audio transcription
- **Pexels API** - Free stock footage
- **FFmpeg** - Video editing and compositing
- **Pillow** - Image processing for overlays

## Installation

### 1. Prerequisites

Install FFmpeg:

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# Verify installation
ffmpeg -version
```

### 2. Clone Repository

```bash
git clone <repository-url>
cd video-engine
```

### 3. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```bash
# Required API Keys
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
PEXELS_API_KEY=your_pexels_api_key_here
```

#### Getting API Keys

**ElevenLabs** (Voiceover):
- Sign up at [elevenlabs.io](https://elevenlabs.io)
- Free tier: 10,000 characters/month
- Creator tier: $5/month for 30,000 characters
- Get API key from Settings → API Keys

**OpenAI** (Whisper for captions):
- Sign up at [platform.openai.com](https://platform.openai.com)
- Add payment method (usage-based pricing)
- Transcription: $0.006 per minute
- Get API key from API Keys section

**Pexels** (Stock Footage):
- Sign up at [pexels.com/api](https://www.pexels.com/api/)
- 100% free, no credit card required
- Get API key from your account

## Quick Start

### Basic Usage

```python
from src.video_producer import create_video

# Client configuration
client_config = {
    "business_name": "ABC Heating & Cooling",
    "industry": "hvac",
    "brand_colors": ["#FF6B35", "#004E89"],
    # Optional: "logo_path": "path/to/logo.png"
}

# Video configuration
video_config = {
    "title": "Summer AC Maintenance",
    "type": "educational",  # educational, promotional, seasonal, etc.
    "voice": "professional_male",
    "add_captions": True,
    "num_clips": 5
}

# Your script
script = """
Is your AC ready for summer? Regular maintenance prevents costly breakdowns.
Our certified technicians check refrigerant levels, clean coils, and test performance.
Schedule your tune-up today and stay cool all season long.
"""

# Create video
metadata = create_video(script, client_config, video_config)

print(f"Video created: {metadata['video_path']}")
print(f"Duration: {metadata['duration']:.2f} seconds")
```

### Run Example Videos

```bash
python examples/example_usage.py
```

This will show example configurations for:
- HVAC summer service video
- Plumbing emergency service video
- Med spa facial treatment video

### Run Tests

```bash
python tests/test_video_producer.py
```

## Project Structure

```
video-engine/
├── src/
│   ├── video_producer.py         # Main orchestrator
│   ├── voiceover_generator.py    # ElevenLabs integration
│   ├── stock_footage_manager.py  # Pexels API client
│   ├── video_editor.py           # FFmpeg wrapper
│   ├── caption_generator.py      # Whisper transcription
│   ├── brand_overlay.py          # Logo/text overlays
│   └── utils.py                  # Helper functions
├── config/
│   ├── settings.py               # Configuration
│   └── video_templates.json      # Video type templates
├── assets/
│   ├── fonts/                    # Custom fonts
│   ├── music/                    # Background music
│   ├── templates/                # Brand templates
│   └── stock_cache/              # Downloaded clips cache
├── output/
│   ├── videos/                   # Finished videos
│   ├── audio/                    # Generated voiceovers
│   ├── captions/                 # SRT caption files
│   └── temp/                     # Temporary files
├── examples/
│   └── example_usage.py          # Usage examples
├── tests/
│   └── test_video_producer.py   # Test suite
├── requirements.txt
├── .env.example
└── README.md
```

## Video Types

The system includes templates for different video types:

### Educational
- **Purpose**: Teaching/informing viewers
- **Pacing**: Slow, clear delivery
- **Music**: Calm corporate
- **Best for**: How-to guides, tips, explanations

### Promotional
- **Purpose**: Driving sales/action
- **Pacing**: Fast, energetic
- **Music**: Upbeat corporate
- **Best for**: Special offers, product launches

### Seasonal
- **Purpose**: Timely relevance
- **Pacing**: Medium
- **Music**: Cheerful
- **Best for**: Holiday promotions, seasonal services

### Emergency
- **Purpose**: Urgent services
- **Pacing**: Fast, direct
- **Music**: Urgent
- **Best for**: 24/7 services, emergency response

## Customization

### Voice Profiles

Available voices (from ElevenLabs):

- `professional_male` - Clear, authoritative (Josh)
- `professional_female` - Warm, trustworthy (Rachel)
- `calm_male` - Soothing, reassuring (Antoni)
- `friendly_female` - Energetic, engaging (Elli)

### Brand Colors

Provide brand colors as hex codes:

```python
client_config = {
    "brand_colors": ["#FF6B35", "#004E89"]
}
```

The first color is used for lower-third overlays.

### Logo Overlay

Add a logo to your videos:

```python
client_config = {
    "logo_path": "assets/clients/abc/logo.png",
    "logo_position": "bottom_right",  # top_right, top_left, bottom_left
    "logo_scale": 0.15,  # 15% of video width
    "logo_opacity": 0.8   # 80% opacity
}
```

### Background Music

Add background music:

```python
video_config = {
    "music": "assets/music/corporate_calm.mp3"
}
```

Music volume is automatically adjusted (default: 15% volume).

### Caption Styling

Captions use the following default style:
- Font: Arial
- Size: 24pt
- Color: White text on black semi-transparent background
- Position: Bottom center

Customize in `config/settings.py` → `CAPTION_STYLE`

## Batch Processing

Create multiple videos at once:

```python
from src.video_producer import VideoProducer

producer = VideoProducer()

scripts = [
    {
        "text": "Script for video 1...",
        "title": "Summer AC Tips"
    },
    {
        "text": "Script for video 2...",
        "title": "Winter Heating"
    },
    # ... more scripts
]

results = producer.create_batch(
    scripts=scripts,
    client_config=client_config,
    video_config_template=video_config
)

for result in results:
    if 'error' not in result:
        print(f"✓ Created: {result['video_path']}")
    else:
        print(f"✗ Failed: {result['error']}")
```

## Cost Analysis

Estimated cost per 60-second video:

| Component | Provider | Cost |
|-----------|----------|------|
| Voiceover (200 chars) | ElevenLabs | $0.034 |
| Transcription (1 min) | OpenAI Whisper | $0.006 |
| Stock Footage (5 clips) | Pexels | $0.00 (free) |
| **Total** | | **~$0.04** |

**Monthly costs for 100 videos**: ~$4.00

Note: Using paid stock footage (Storyblocks) would add ~$0.50 per clip.

## Performance

- **Setup time**: 5-10 seconds (initialization)
- **Voiceover generation**: 5-15 seconds
- **Stock footage download**: 30-90 seconds (first time, then cached)
- **Video editing**: 30-60 seconds
- **Total time per video**: 2-5 minutes

## Troubleshooting

### FFmpeg Not Found

```bash
# Verify FFmpeg is installed
ffmpeg -version

# If not installed, install it (see Installation section)
```

### API Key Errors

```
Error: ElevenLabs API key is required
```

**Solution**: Make sure `.env` file exists and contains valid API keys.

### Video Quality Issues

To increase quality, edit `config/settings.py`:

```python
VIDEO_CODEC_SETTINGS = {
    "codec": "libx264",
    "preset": "slow",  # Change from "medium" to "slow"
    "crf": 20,         # Lower = better quality (default: 23)
    ...
}
```

### Out of Memory

For batch processing, process videos in smaller batches:

```python
# Instead of 100 videos at once
batch_size = 10
for i in range(0, len(all_scripts), batch_size):
    batch = all_scripts[i:i+batch_size]
    results = producer.create_batch(batch, client_config, video_config)
```

### Stock Footage Not Relevant

Improve keyword extraction by:
1. Writing more specific scripts
2. Adding industry-specific keywords manually
3. Editing `INDUSTRY_KEYWORDS` in `config/settings.py`

## Advanced Usage

### Custom Video Template

Create a custom video template in `config/video_templates.json`:

```json
{
  "my_custom_type": {
    "name": "My Custom Type",
    "description": "Custom video type description",
    "default_duration": 45,
    "pacing": "medium",
    "music_genre": "upbeat",
    "music_volume": 0.18,
    "transition_type": "fade",
    "voice_tone": "professional_female"
  }
}
```

### Direct Component Usage

Use individual components:

```python
# Generate voiceover only
from src.voiceover_generator import generate_voiceover

result = generate_voiceover(
    text="Your script here",
    voice="professional_male"
)

# Get stock footage only
from src.stock_footage_manager import get_stock_footage

clips = get_stock_footage(
    script="Your script here",
    industry="hvac",
    num_clips=5
)
```

## Roadmap

- [ ] Add more video templates
- [ ] Support for vertical (9:16) video format
- [ ] Storyblocks API integration
- [ ] Custom music integration
- [ ] A/B testing support for scripts
- [ ] Web dashboard for video management
- [ ] Direct upload to YouTube/social media

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Create an issue]
- Email: support@example.com

## Credits

- ElevenLabs for AI voiceover technology
- OpenAI for Whisper transcription
- Pexels for free stock footage
- FFmpeg for video processing

---

Built with ❤️ for trades businesses and med spas
