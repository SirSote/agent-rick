#!/usr/bin/env python3
"""
Agent Rick - Remotion Video Generation
Generates videos using Remotion for high-quality motion graphics
"""

import subprocess
import json
import shutil
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Optional

# Paths
PROJECT_ROOT = Path(__file__).parent
REMOTION_DIR = PROJECT_ROOT / "remotion"
RENDER_SCRIPT = REMOTION_DIR / "render.js"


@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class Scene:
    type: str  # title, counter, diagram, compare, steps, text
    text: Optional[str] = None
    trigger_word: Optional[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    data: Optional[dict] = None


def generate_video_remotion(
    audio_path: Path,
    duration: float,
    words: List[Word],
    output_path: Path,
    scenes: Optional[List[Scene]] = None,
) -> Path:
    """
    Generate video using Remotion

    Args:
        audio_path: Path to audio file
        duration: Audio duration in seconds
        words: List of words with timestamps
        output_path: Where to save the video
        scenes: Optional list of scene definitions

    Returns:
        Path to generated video
    """
    audio_path = Path(audio_path)
    output_path = Path(output_path)

    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    if not RENDER_SCRIPT.exists():
        raise FileNotFoundError(f"Remotion render script not found: {RENDER_SCRIPT}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Copy audio to Remotion public folder (required for bundled rendering)
    remotion_public = REMOTION_DIR / "public"
    remotion_public.mkdir(exist_ok=True)
    audio_dest = remotion_public / "audio.wav"
    shutil.copy(audio_path, audio_dest)

    # Build props for Remotion
    # Using staticFile() naming convention - "audio.wav" will be resolved via public folder
    props = {
        "audioUrl": "audio.wav",  # Relative to public folder, resolved by staticFile()
        "words": [asdict(w) if hasattr(w, '__dataclass_fields__') else w for w in words],
        "scenes": [asdict(s) if hasattr(s, '__dataclass_fields__') else s for s in (scenes or [])],
    }

    # Write props to temp file
    props_file = output_path.parent / "remotion_props.json"
    with open(props_file, "w") as f:
        json.dump(props, f, indent=2)

    print(f"Rendering with Remotion ({duration:.1f}s)...")

    # Run Remotion render
    cmd = [
        "node",
        str(RENDER_SCRIPT),
        "--props", str(props_file),
        "--output", str(output_path),
        "--duration", str(duration),
    ]

    result = subprocess.run(
        cmd,
        cwd=str(REMOTION_DIR),
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"Remotion error: {result.stderr}")
        raise RuntimeError(f"Remotion render failed: {result.stderr}")

    print(result.stdout)

    if not output_path.exists():
        raise RuntimeError(f"Video was not created: {output_path}")

    # Cleanup temp audio
    audio_dest.unlink(missing_ok=True)

    print(f"Video saved: {output_path}")
    return output_path


if __name__ == "__main__":
    # Test with sample data
    test_words = [
        Word("This", 0.0, 0.3),
        Word("is", 0.3, 0.5),
        Word("a", 0.5, 0.6),
        Word("test", 0.6, 1.0),
        Word("of", 1.0, 1.2),
        Word("the", 1.2, 1.4),
        Word("Remotion", 1.4, 2.0),
        Word("renderer.", 2.0, 2.5),
    ]

    output = PROJECT_ROOT / "output" / "test_remotion.mp4"

    # This would need a real audio file
    print("Test mode - would render with Remotion")
    print(f"Words: {len(test_words)}")
    print(f"Output: {output}")
