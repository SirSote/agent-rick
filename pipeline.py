#!/usr/bin/env python3
"""
DEPRECATED. Live entry is rick_pipeline.py (Remotion).

This file is the old FFmpeg-only path. Keep it only as an emergency
(`python rick_pipeline.py --no-remotion`). Do not add features here.
"""
import sys

print(
    "DEPRECATED: use python rick_pipeline.py  (this is the old FFmpeg path)",
    file=sys.stderr,
)

import argparse
from pathlib import Path
from datetime import datetime

from generate_voice import generate_voice
from generate_video import generate_video
from generate_script import generate_script

# Optional Remotion support
try:
    from generate_video_remotion import generate_video_remotion
    REMOTION_AVAILABLE = True
except ImportError:
    REMOTION_AVAILABLE = False


def run_pipeline(
    script: str,
    output_dir: Path = None,
    name: str = None,
    voice: str = "amy",
    use_remotion: bool = False
) -> Path:
    """
    Full pipeline: script text → finished video

    Args:
        script: The narration text
        output_dir: Where to save output files
        name: Base name for output files
        voice: "amy" (female) or "lessac" (male)
        use_remotion: Use Remotion for high-quality rendering

    Returns:
        Path to the generated video
    """

    # Setup output directory
    if output_dir is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path(__file__).parent / "output" / timestamp

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if name is None:
        name = "video"

    print("=" * 50)
    print("AGENT RICK - Video Generation Pipeline")
    print("=" * 50)

    # Step 1: Generate voice + timestamps
    print("\n[1/2] Generating voice...")
    voice_result = generate_voice(
        text=script,
        output_dir=output_dir,
        name=name,
        voice=voice
    )

    # Step 2: Generate video with captions
    video_path = output_dir / f"{name}.mp4"

    if use_remotion and REMOTION_AVAILABLE:
        print("\n[2/2] Generating video (Remotion)...")
        generate_video_remotion(
            audio_path=voice_result.audio_path,
            duration=voice_result.duration,
            words=voice_result.words,
            output_path=video_path
        )
    else:
        if use_remotion and not REMOTION_AVAILABLE:
            print("\n[2/2] Remotion not available, using FFmpeg...")
        else:
            print("\n[2/2] Generating video (FFmpeg)...")
        generate_video(
            audio_path=voice_result.audio_path,
            duration=voice_result.duration,
            words=voice_result.words,
            output_path=video_path
        )

    print("\n" + "=" * 50)
    print("COMPLETE!")
    print("=" * 50)
    print(f"Video: {video_path}")
    print(f"Duration: {voice_result.duration:.1f}s")
    print(f"Words: {len(voice_result.words)}")
    print(f"\nPlay: vlc {video_path}")

    return video_path


# Example scripts for testing
EXAMPLE_SCRIPTS = {
    "battery": """
This is why your phone battery dies faster in the cold.
Lithium ions move through a liquid electrolyte inside your battery.
When temperatures drop, that liquid gets thick, like cold honey.
The ions can't flow as fast, so you get less power output.
At negative 20 degrees, you can lose up to 50 percent capacity.
But here's the thing. It's not permanent damage.
Warm your phone back up, and the battery returns to normal.
    """,

    "cache": """
This is why apps load instantly the second time you open them.
The first time you visit a website, your browser downloads everything.
Images, scripts, fonts, the whole page.
But it also saves copies in a hidden folder called the cache.
Next time you visit, your browser checks the cache first.
If the files haven't changed, it loads them locally.
That's 10 times faster than downloading again.
Your browser is basically time traveling to the past version it already has.
    """,

    "jpeg": """
Ever wonder why JPEG files are so small?
A raw photo from your camera is about 25 megabytes.
The same image as a JPEG? Maybe 2 megabytes.
Here's the trick. JPEG throws away data your eyes won't notice.
It groups pixels into 8 by 8 blocks.
Then it removes tiny color variations humans can't perceive.
You lose about 90 percent of the original data.
But your brain fills in the gaps, so the image still looks sharp.
It's compression through psychology.
    """,
}


def main():
    parser = argparse.ArgumentParser(description="Agent Rick Video Pipeline")
    parser.add_argument("--topic", "-t", help="Generate script from topic using AI")
    parser.add_argument("--script", "-s", help="Script text or name of example (battery, cache, jpeg)")
    parser.add_argument("--file", "-f", help="Path to script text file")
    parser.add_argument("--output", "-o", help="Output directory")
    parser.add_argument("--name", "-n", help="Output file name (auto-generated from topic/script if not set)")
    parser.add_argument("--voice", "-v", default="amy", choices=["amy", "lessac"], help="Voice to use")
    parser.add_argument("--list", "-l", action="store_true", help="List example scripts")
    parser.add_argument("--ollama-only", action="store_true", help="Only use Ollama for script generation")
    parser.add_argument("--openrouter-only", action="store_true", help="Only use OpenRouter for script generation")
    parser.add_argument("--remotion", "-r", action="store_true", help="Use Remotion for high-quality video rendering")

    args = parser.parse_args()

    if args.list:
        print("Available example scripts:")
        for name, script in EXAMPLE_SCRIPTS.items():
            first_line = script.strip().split('\n')[0]
            print(f"  {name}: {first_line[:50]}...")
        return

    # Get script text
    script = None
    auto_name = "video"

    if args.topic:
        # Generate script from topic using AI
        print("=" * 50)
        print("AGENT RICK - AI Script Generation")
        print("=" * 50)
        print(f"\nTopic: {args.topic}\n")

        use_openrouter = not args.ollama_only
        use_ollama = not args.openrouter_only

        result = generate_script(
            args.topic,
            use_openrouter=use_openrouter,
            use_ollama=use_ollama
        )

        script = result.script
        auto_name = result.title.lower().replace(" ", "_")[:30]

        print(f"\nGenerated: {result.title}")
        print(f"Hook: {result.hook}")
        print(f"Duration estimate: {result.duration_estimate}s")
        print(f"Script: {len(script)} chars\n")

    elif args.file:
        with open(args.file) as f:
            script = f.read()
        auto_name = Path(args.file).stem

    elif args.script:
        if args.script in EXAMPLE_SCRIPTS:
            script = EXAMPLE_SCRIPTS[args.script]
            auto_name = args.script
        else:
            script = args.script

    else:
        # Default: use battery example
        print("No script provided, using 'battery' example")
        print("Use --topic 'your topic' to generate a script with AI")
        print("Use --list to see all examples, or --script 'your text here'")
        script = EXAMPLE_SCRIPTS["battery"]
        auto_name = "battery"

    output_dir = Path(args.output) if args.output else None
    name = args.name if args.name else auto_name

    run_pipeline(
        script=script.strip(),
        output_dir=output_dir,
        name=name,
        voice=args.voice,
        use_remotion=args.remotion
    )


if __name__ == "__main__":
    main()
