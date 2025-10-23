"""
Example usage of the Video Production Pipeline.

This script demonstrates how to create marketing videos for different industries.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.video_producer import VideoProducer


# Example scripts for different industries
EXAMPLE_SCRIPTS = {
    "hvac_summer": {
        "script": """
        Is your AC struggling to keep up this summer? Don't sweat it.
        ABC Heating & Cooling offers same-day service with certified technicians.
        We'll diagnose the problem and get your system running efficiently.
        Call us today for a free estimate and stay cool all season long.
        """,
        "title": "Summer AC Service",
        "type": "seasonal"
    },

    "hvac_maintenance": {
        "script": """
        Regular AC maintenance can prevent costly breakdowns and extend your system's life.
        Our certified technicians check refrigerant levels, clean coils, and test performance.
        Schedule your tune-up today and enjoy reliable comfort all year.
        ABC Heating & Cooling - your trusted HVAC experts.
        """,
        "title": "AC Maintenance Tips",
        "type": "educational"
    },

    "plumbing_emergency": {
        "script": """
        Plumbing emergency? We're here to help, 24/7.
        Burst pipes, clogged drains, or water heater failures - we handle it all.
        Fast response, expert service, guaranteed results.
        Call now for immediate assistance. We're just a phone call away.
        """,
        "title": "24/7 Emergency Plumbing",
        "type": "emergency"
    },

    "plumbing_upgrade": {
        "script": """
        Thinking about upgrading your plumbing fixtures?
        Modern faucets and toilets can save water and reduce your bills.
        We offer professional installation with a satisfaction guarantee.
        Contact us today for a free consultation and transform your bathroom.
        """,
        "title": "Bathroom Fixture Upgrades",
        "type": "promotional"
    },

    "electrical_safety": {
        "script": """
        Outdated electrical systems can be dangerous.
        Flickering lights, warm outlets, or frequent breaker trips are warning signs.
        Our licensed electricians provide thorough safety inspections.
        Protect your home and family - schedule your inspection today.
        """,
        "title": "Electrical Safety Inspection",
        "type": "educational"
    },

    "medspa_facial": {
        "script": """
        Reveal your natural glow with our signature facial treatments.
        Customized to your skin type, our treatments cleanse, hydrate, and rejuvenate.
        Experience luxury and relaxation in our tranquil spa environment.
        Book your appointment today and discover radiant, healthy skin.
        """,
        "title": "Signature Facial Treatment",
        "type": "promotional"
    }
}


def create_example_videos():
    """Create example videos for different industries."""
    print("=" * 60)
    print("VIDEO PRODUCTION PIPELINE - EXAMPLE VIDEOS")
    print("=" * 60)
    print()

    # Initialize producer
    try:
        producer = VideoProducer()
        print("✓ VideoProducer initialized\n")
    except Exception as e:
        print(f"✗ Failed to initialize VideoProducer: {e}")
        print("\nMake sure you have:")
        print("1. Created a .env file with your API keys")
        print("2. Installed FFmpeg")
        print("3. Installed all Python dependencies")
        return

    # Example 1: HVAC Company
    print("\n" + "=" * 60)
    print("EXAMPLE 1: HVAC Company - Summer AC Service")
    print("=" * 60)

    hvac_client = {
        "business_name": "ABC Heating & Cooling",
        "industry": "hvac",
        "brand_colors": ["#FF6B35", "#004E89"]
    }

    hvac_video_config = {
        "title": EXAMPLE_SCRIPTS["hvac_summer"]["title"],
        "type": EXAMPLE_SCRIPTS["hvac_summer"]["type"],
        "voice": "professional_male",
        "add_captions": True,
        "num_clips": 4
    }

    # Estimate cost first
    cost = producer.estimate_cost(
        EXAMPLE_SCRIPTS["hvac_summer"]["script"],
        num_clips=4
    )

    print(f"\nScript: {EXAMPLE_SCRIPTS['hvac_summer']['script'].strip()}")
    print(f"\nEstimated cost: ${cost['total']:.4f}")
    print(f"Estimated duration: {cost['estimated_duration']:.1f}s")

    # Uncomment to actually create the video:
    # print("\nCreating video...")
    # metadata = producer.create_video(
    #     script=EXAMPLE_SCRIPTS["hvac_summer"]["script"],
    #     client_config=hvac_client,
    #     video_config=hvac_video_config
    # )
    # print(f"✓ Video created: {metadata['video_path']}")

    # Example 2: Plumbing Company
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Plumbing Company - Emergency Service")
    print("=" * 60)

    plumbing_client = {
        "business_name": "Quick Fix Plumbing",
        "industry": "plumbing",
        "brand_colors": ["#0066CC", "#FF9900"]
    }

    plumbing_video_config = {
        "title": EXAMPLE_SCRIPTS["plumbing_emergency"]["title"],
        "type": EXAMPLE_SCRIPTS["plumbing_emergency"]["type"],
        "voice": "professional_male",
        "add_captions": True,
        "num_clips": 3
    }

    cost = producer.estimate_cost(
        EXAMPLE_SCRIPTS["plumbing_emergency"]["script"],
        num_clips=3
    )

    print(f"\nScript: {EXAMPLE_SCRIPTS['plumbing_emergency']['script'].strip()}")
    print(f"\nEstimated cost: ${cost['total']:.4f}")
    print(f"Estimated duration: {cost['estimated_duration']:.1f}s")

    # Example 3: Med Spa
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Med Spa - Facial Treatment")
    print("=" * 60)

    medspa_client = {
        "business_name": "Radiance Med Spa",
        "industry": "medspa",
        "brand_colors": ["#D4AF37", "#8B7355"]
    }

    medspa_video_config = {
        "title": EXAMPLE_SCRIPTS["medspa_facial"]["title"],
        "type": EXAMPLE_SCRIPTS["medspa_facial"]["type"],
        "voice": "friendly_female",
        "add_captions": True,
        "num_clips": 5
    }

    cost = producer.estimate_cost(
        EXAMPLE_SCRIPTS["medspa_facial"]["script"],
        num_clips=5
    )

    print(f"\nScript: {EXAMPLE_SCRIPTS['medspa_facial']['script'].strip()}")
    print(f"\nEstimated cost: ${cost['total']:.4f}")
    print(f"Estimated duration: {cost['estimated_duration']:.1f}s")

    # Batch creation example
    print("\n" + "=" * 60)
    print("BATCH CREATION EXAMPLE")
    print("=" * 60)
    print("\nYou can also create multiple videos in batch:")
    print("""
    scripts = [
        {"text": script1, "title": "Video 1"},
        {"text": script2, "title": "Video 2"},
        {"text": script3, "title": "Video 3"}
    ]

    results = producer.create_batch(
        scripts=scripts,
        client_config=client_config,
        video_config_template=video_config
    )
    """)

    print("\n" + "=" * 60)
    print("NEXT STEPS")
    print("=" * 60)
    print("""
1. Set up your API keys in .env file:
   - ELEVENLABS_API_KEY
   - OPENAI_API_KEY
   - PEXELS_API_KEY

2. Install FFmpeg if not already installed

3. Uncomment the video creation code above to generate actual videos

4. Customize the scripts and configurations for your clients

5. Use the batch creation feature to generate multiple videos at scale
    """)


if __name__ == "__main__":
    create_example_videos()
