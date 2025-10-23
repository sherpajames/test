#!/usr/bin/env python
"""
Command-line tool for creating videos with the Video Production Pipeline.

Usage:
    python create_video.py --script "Your script text" --business "Business Name" --industry hvac

Or use a script file:
    python create_video.py --script-file script.txt --business "Business Name" --industry hvac
"""
import argparse
import sys
from pathlib import Path

from src.video_producer import VideoProducer


def main():
    parser = argparse.ArgumentParser(
        description="Create a marketing video from a script"
    )

    # Script input (either text or file)
    script_group = parser.add_mutually_exclusive_group(required=True)
    script_group.add_argument(
        "--script",
        type=str,
        help="Video script text"
    )
    script_group.add_argument(
        "--script-file",
        type=str,
        help="Path to file containing script text"
    )

    # Client configuration
    parser.add_argument(
        "--business",
        type=str,
        required=True,
        help="Business name"
    )
    parser.add_argument(
        "--industry",
        type=str,
        choices=["hvac", "plumbing", "electrical", "medspa"],
        required=True,
        help="Industry type"
    )
    parser.add_argument(
        "--logo",
        type=str,
        help="Path to logo image (PNG recommended)"
    )
    parser.add_argument(
        "--brand-color",
        type=str,
        default="#FF6B35",
        help="Primary brand color (hex code, e.g., #FF6B35)"
    )

    # Video configuration
    parser.add_argument(
        "--title",
        type=str,
        default="Marketing Video",
        help="Video title"
    )
    parser.add_argument(
        "--type",
        type=str,
        choices=["educational", "promotional", "seasonal", "howto", "faq", "emergency"],
        default="educational",
        help="Video type"
    )
    parser.add_argument(
        "--voice",
        type=str,
        choices=["professional_male", "professional_female", "calm_male", "friendly_female"],
        default="professional_male",
        help="Voice profile"
    )
    parser.add_argument(
        "--num-clips",
        type=int,
        default=5,
        help="Number of stock footage clips to use"
    )
    parser.add_argument(
        "--no-captions",
        action="store_true",
        help="Don't add captions to video"
    )
    parser.add_argument(
        "--music",
        type=str,
        help="Path to background music file"
    )

    # Other options
    parser.add_argument(
        "--estimate-only",
        action="store_true",
        help="Only estimate cost, don't create video"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output filename (optional)"
    )

    args = parser.parse_args()

    # Load script
    if args.script:
        script = args.script
    else:
        script_path = Path(args.script_file)
        if not script_path.exists():
            print(f"Error: Script file not found: {args.script_file}")
            return 1

        with open(script_path, 'r', encoding='utf-8') as f:
            script = f.read()

    # Build configuration
    client_config = {
        "business_name": args.business,
        "industry": args.industry,
        "brand_colors": [args.brand_color]
    }

    if args.logo:
        client_config["logo_path"] = args.logo

    video_config = {
        "title": args.title,
        "type": args.type,
        "voice": args.voice,
        "add_captions": not args.no_captions,
        "num_clips": args.num_clips
    }

    if args.music:
        video_config["music"] = args.music

    if args.output:
        video_config["output_filename"] = args.output

    # Initialize producer
    print("Initializing Video Production Pipeline...")
    try:
        producer = VideoProducer()
    except Exception as e:
        print(f"\nError: {e}")
        print("\nMake sure you have:")
        print("1. Created a .env file with your API keys")
        print("2. Installed FFmpeg")
        print("3. Installed all Python dependencies (pip install -r requirements.txt)")
        return 1

    # Estimate cost
    print("\n" + "=" * 60)
    print("COST ESTIMATE")
    print("=" * 60)

    cost = producer.estimate_cost(script, num_clips=args.num_clips)
    print(f"Voiceover:        ${cost['voiceover']:.4f}")
    print(f"Transcription:    ${cost['transcription']:.4f}")
    print(f"Stock footage:    ${cost['stock_footage']:.4f}")
    print(f"Total:            ${cost['total']:.4f}")
    print(f"Estimated duration: {cost['estimated_duration']:.1f}s")

    if args.estimate_only:
        print("\nEstimate only - not creating video.")
        return 0

    # Create video
    print("\n" + "=" * 60)
    print("CREATING VIDEO")
    print("=" * 60)
    print(f"Business: {args.business}")
    print(f"Industry: {args.industry}")
    print(f"Type: {args.type}")
    print(f"Voice: {args.voice}")
    print(f"Clips: {args.num_clips}")
    print(f"Captions: {'Yes' if not args.no_captions else 'No'}")
    print()

    try:
        metadata = producer.create_video(
            script=script,
            client_config=client_config,
            video_config=video_config
        )

        print("\n" + "=" * 60)
        print("SUCCESS!")
        print("=" * 60)
        print(f"Video created: {metadata['video_path']}")
        print(f"Duration: {metadata['duration']:.2f}s")
        print(f"Metadata saved: {metadata['video_path'].replace('.mp4', '_metadata.json')}")

        return 0

    except Exception as e:
        print("\n" + "=" * 60)
        print("ERROR")
        print("=" * 60)
        print(f"Failed to create video: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
