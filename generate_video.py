#!/usr/bin/env python3
"""
Agent Rick - Video Generation
Creates videos with animated word-by-word captions
"""

import subprocess
import json
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional

# SirSote Style
COLORS = {
    "primary": "#00FF41",    # Matrix green
    "bg": "#0D0D0D",         # Deep black
    "accent": "#FF3366",     # Hot pink
    "text": "#FFFFFF",       # White
}

# Video settings
WIDTH = 1080
HEIGHT = 1920
FPS = 30


@dataclass
class Word:
    text: str
    start: float
    end: float


def load_timestamps(json_path: Path) -> tuple:
    """Load word timestamps from JSON file"""
    with open(json_path) as f:
        data = json.load(f)

    words = [Word(**w) for w in data["words"]]
    return data["audio_path"], data["duration"], words


def generate_ass_subtitles(
    words: List[Word],
    output_path: Path,
    style: str = "default"
) -> Path:
    """
    Generate ASS subtitle file with word-by-word animation
    """

    # ASS header with SirSote styling
    ass_header = f"""[Script Info]
Title: Agent Rick Captions
ScriptType: v4.00+
PlayResX: {WIDTH}
PlayResY: {HEIGHT}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,JetBrains Mono,72,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,2,50,50,200,1
Style: Highlight,JetBrains Mono,80,&H0041FF00,&H000000FF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,4,2,2,50,50,200,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def format_time(seconds: float) -> str:
        """Convert seconds to ASS timestamp format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours}:{minutes:02d}:{secs:05.2f}"

    lines = [ass_header]

    # Group words into display chunks (3-5 words per line)
    chunk_size = 4
    chunks = []
    current_chunk = []

    for word in words:
        current_chunk.append(word)
        if len(current_chunk) >= chunk_size or word.text.endswith(('.', '!', '?', ',')):
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = []

    if current_chunk:
        chunks.append(current_chunk)

    # Generate subtitle events
    for chunk in chunks:
        if not chunk:
            continue

        chunk_start = chunk[0].start
        chunk_end = chunk[-1].end + 0.3  # Small buffer

        # Build text with karaoke timing
        text_parts = []
        for i, word in enumerate(chunk):
            # Duration in centiseconds
            word_duration = int((word.end - word.start) * 100)

            if i == 0:
                # First word starts highlighted
                text_parts.append(f"{{\\k{word_duration}}}{word.text}")
            else:
                # Gap before this word
                gap = int((word.start - chunk[i-1].end) * 100)
                if gap > 0:
                    text_parts.append(f"{{\\k{gap}}}")
                text_parts.append(f"{{\\k{word_duration}}}{word.text}")

        text = " ".join(text_parts)

        # Add event line
        start_ts = format_time(chunk_start)
        end_ts = format_time(chunk_end)
        lines.append(f"Dialogue: 0,{start_ts},{end_ts},Default,,0,0,0,,{text}")

    # Write ASS file
    with open(output_path, 'w') as f:
        f.write('\n'.join(lines))

    return output_path


def generate_simple_captions(
    words: List[Word],
    output_path: Path,
    words_per_caption: int = 4
) -> Path:
    """
    Generate simple SRT-style captions for FFmpeg drawtext
    Returns a text file with timestamp:text pairs
    """

    captions = []
    current_words = []

    for word in words:
        current_words.append(word)

        # Create caption when we hit word limit or sentence end
        if len(current_words) >= words_per_caption or word.text.endswith(('.', '!', '?')):
            if current_words:
                text = ' '.join(w.text for w in current_words)
                start = current_words[0].start
                end = current_words[-1].end
                captions.append({
                    "start": start,
                    "end": end,
                    "text": text
                })
                current_words = []

    # Handle remaining words
    if current_words:
        text = ' '.join(w.text for w in current_words)
        start = current_words[0].start
        end = current_words[-1].end
        captions.append({
            "start": start,
            "end": end,
            "text": text
        })

    with open(output_path, 'w') as f:
        json.dump(captions, f, indent=2)

    return output_path


def escape_ffmpeg_text(text: str) -> str:
    """Escape special characters for FFmpeg drawtext filter"""
    # Order matters: escape backslash first
    replacements = [
        ("\\", "\\\\"),
        ("'", "'\\''"),
        (":", "\\:"),
        ("%", "\\%"),
        ("[", "\\["),
        ("]", "\\]"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def generate_video(
    audio_path: Path,
    duration: float,
    words: List[Word],
    output_path: Path,
    background_color: str = "#0D0D0D",
    font_path: Optional[str] = None
) -> Path:
    """
    Generate video with animated captions using FFmpeg
    """

    audio_path = Path(audio_path)
    output_path = Path(output_path)

    # Validate inputs
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    if not words:
        raise ValueError("Words list cannot be empty")

    if duration <= 0:
        raise ValueError(f"Invalid duration: {duration}")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Generate caption data
    captions_json = output_path.parent / "captions.json"
    generate_simple_captions(words, captions_json)

    with open(captions_json) as f:
        captions = json.load(f)

    # Build FFmpeg filter for each caption
    # Using drawtext filter with enable expressions
    drawtext_filters = []

    for i, cap in enumerate(captions):
        # Escape special characters for FFmpeg
        text = escape_ffmpeg_text(cap["text"])

        # Position: center of screen, slightly below middle
        x = "(w-text_w)/2"
        y = "h*0.75"

        # Font settings
        fontsize = 64
        fontcolor = "white"
        borderw = 3
        bordercolor = "black"

        # Create drawtext filter with time-based enable
        start = cap["start"]
        end = cap["end"]

        filter_str = (
            f"drawtext=text='{text}':"
            f"fontsize={fontsize}:"
            f"fontcolor={fontcolor}:"
            f"borderw={borderw}:"
            f"bordercolor={bordercolor}:"
            f"x={x}:y={y}:"
            f"enable='between(t,{start},{end})'"
        )
        drawtext_filters.append(filter_str)

    # Combine all filters
    filter_complex = ",".join(drawtext_filters)

    # FFmpeg command
    cmd = [
        "ffmpeg", "-y",
        # Create solid color background
        "-f", "lavfi",
        "-i", f"color=c={background_color.replace('#', '0x')}:s={WIDTH}x{HEIGHT}:d={duration}:r={FPS}",
        # Add audio
        "-i", str(audio_path),
        # Apply caption filters
        "-vf", filter_complex,
        # Output settings
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(output_path)
    ]

    print(f"Rendering video...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"FFmpeg error: {result.stderr}")
        raise RuntimeError("Video generation failed")

    print(f"Video saved: {output_path}")
    return output_path


def create_video_from_timestamps(
    timestamps_json: Path,
    output_path: Path
) -> Path:
    """
    Create video from a timestamps JSON file
    (output of generate_voice.py)
    """

    audio_path, duration, words = load_timestamps(timestamps_json)

    return generate_video(
        audio_path=audio_path,
        duration=duration,
        words=words,
        output_path=output_path
    )


if __name__ == "__main__":
    import sys

    # Check for input file
    project_dir = Path(__file__).parent
    test_json = project_dir / "output" / "test" / "test_script_timestamps.json"

    if not test_json.exists():
        print("Run generate_voice.py first to create test audio")
        sys.exit(1)

    output_video = project_dir / "output" / "test" / "test_video.mp4"

    print("Creating video from timestamps...")
    create_video_from_timestamps(test_json, output_video)

    print(f"\nDone! Video: {output_video}")
    print(f"Play with: vlc {output_video}")
