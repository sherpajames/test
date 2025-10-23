# Quick Start Guide

Get up and running with the Video Production Pipeline in 5 minutes.

## 1. Install FFmpeg

### Ubuntu/Debian
```bash
sudo apt update && sudo apt install ffmpeg -y
```

### macOS
```bash
brew install ffmpeg
```

### Windows
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH.

Verify:
```bash
ffmpeg -version
```

## 2. Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 3. Set Up API Keys

Create `.env` file:
```bash
cp .env.example .env
```

Edit `.env`:
```bash
ELEVENLABS_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
PEXELS_API_KEY=your_key_here
```

### Get API Keys:

**ElevenLabs** (5 min):
1. Go to [elevenlabs.io](https://elevenlabs.io)
2. Sign up (free tier available)
3. Go to Settings → API Keys
4. Copy your API key

**OpenAI** (5 min):
1. Go to [platform.openai.com](https://platform.openai.com)
2. Sign up and add payment method
3. Go to API Keys section
4. Create new secret key

**Pexels** (2 min):
1. Go to [pexels.com/api](https://www.pexels.com/api/)
2. Sign up (100% free)
3. Copy your API key

## 4. Run a Test

```bash
# Test the system
python tests/test_video_producer.py
```

You should see:
```
✓ All utility tests passed!
✓ All config tests passed!
...
```

## 5. Create Your First Video

### Option A: Using Python

```python
from src.video_producer import create_video

client_config = {
    "business_name": "Your Business Name",
    "industry": "hvac",
    "brand_colors": ["#FF6B35"]
}

video_config = {
    "title": "My First Video",
    "type": "promotional",
    "voice": "professional_male",
    "num_clips": 3
}

script = """
Is your AC ready for summer?
We offer professional maintenance and repair.
Call us today for a free estimate!
"""

metadata = create_video(script, client_config, video_config)
print(f"Video created: {metadata['video_path']}")
```

### Option B: Using Command Line

```bash
python create_video.py \
  --script "Is your AC ready for summer? We offer professional service. Call today!" \
  --business "ABC Heating" \
  --industry hvac \
  --type promotional \
  --num-clips 3
```

### Option C: Run Examples

```bash
python examples/example_usage.py
```

## 6. View Your Video

Videos are saved to `output/videos/`:

```bash
# List videos
ls -lh output/videos/

# Play with your default video player
# macOS:
open output/videos/your_video.mp4

# Linux:
xdg-open output/videos/your_video.mp4

# Windows:
start output/videos/your_video.mp4
```

## Next Steps

1. **Customize scripts**: Edit `examples/sample_scripts.txt` for inspiration
2. **Add your logo**: Place logo in `assets/` and use `--logo` flag
3. **Batch create**: Use `VideoProducer.create_batch()` for multiple videos
4. **Read full docs**: See [README.md](README.md) for advanced features

## Common Issues

### "FFmpeg not found"
- Install FFmpeg (see step 1)
- Verify with `ffmpeg -version`

### "API key is required"
- Check `.env` file exists
- Verify API keys are correct
- No quotes around keys in .env

### "No stock footage found"
- Check Pexels API key is valid
- Try different keywords in script
- Check internet connection

### Videos are low quality
- Edit `config/settings.py`
- Lower `crf` value (20 = high quality)
- Change preset to "slow"

## Support

- Issues: [GitHub Issues](https://github.com/...)
- Docs: [README.md](README.md)
- Examples: See `examples/` directory

---

**Estimated time to first video: 15-20 minutes**

(Most time is spent getting API keys - actual setup is ~5 minutes)
