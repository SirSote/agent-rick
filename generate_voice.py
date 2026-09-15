#!/usr/bin/env python3
"""
Agent Rick - Voice Generation
Generates TTS audio and word-level timestamps
"""

import subprocess
import json
import re
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List

from faster_whisper import WhisperModel

# Paths
PIPER_ENV = Path.home() / "piper-env"
PIPER_VOICES = Path.home() / "piper-voices"
VOICE_AMY = PIPER_VOICES / "en_US-amy-medium.onnx"
VOICE_LESSAC = PIPER_VOICES / "en_US-lessac-medium.onnx"


# Pronunciation dictionary for TTS
# Maps words/acronyms to phonetic spellings
PRONUNCIATIONS = {
    "OSINT": "oh-sint",
    "osint": "oh-sint",
    "Osint": "oh-sint",
    "API": "A P I",
    "APIs": "A P I s",
    "CLI": "C L I",
    "SQL": "sequel",
    "HTTPS": "H T T P S",
    "HTTP": "H T T P",
    "URL": "U R L",
    "URLs": "U R L s",
    "JSON": "jay-son",
    "YAML": "yammel",
    "AWS": "A W S",
    "OAuth": "oh-auth",
    "SSH": "S S H",
    "VPN": "V P N",
    "DNS": "D N S",
    "IP": "I P",
    "GPU": "G P U",
    "CPU": "C P U",
    "RAM": "ram",
    "SSD": "S S D",
    "AI": "A I",
    "ML": "M L",
    "LLM": "L L M",
    "NLP": "N L P",
}


def apply_pronunciations(text: str) -> str:
    """Replace technical terms with phonetic spellings for TTS"""
    for term, pronunciation in PRONUNCIATIONS.items():
        # Use word boundary matching to avoid partial replacements
        text = re.sub(rf'\b{re.escape(term)}\b', pronunciation, text)
    return text


@dataclass
class Word:
    text: str
    start: float
    end: float


@dataclass
class VoiceResult:
    audio_path: str
    duration: float
    words: List[Word]


def generate_audio(text: str, output_path: Path, voice: str = "amy") -> Path:
    """Generate audio using Piper TTS"""

    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    # Apply pronunciation fixes for acronyms/technical terms
    text = apply_pronunciations(text)

    voice_model = VOICE_AMY if voice == "amy" else VOICE_LESSAC

    # Use subprocess with stdin to avoid shell injection
    cmd = f'source {PIPER_ENV}/bin/activate && piper --model {voice_model} --output_file {output_path}'

    result = subprocess.run(
        cmd,
        shell=True,
        executable='/bin/bash',
        input=text,
        text=True,
        capture_output=True
    )

    if result.returncode != 0:
        raise RuntimeError(f"Piper TTS failed: {result.stderr}")

    if not output_path.exists():
        raise RuntimeError(f"Failed to generate audio: {output_path}")

    return output_path


def get_word_timestamps(audio_path: Path, model_size: str = "tiny") -> List[Word]:
    """Extract word-level timestamps using faster-whisper"""

    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    segments, info = model.transcribe(
        str(audio_path),
        word_timestamps=True,
        language="en"
    )

    words = []
    for segment in segments:
        if segment.words:
            for w in segment.words:
                words.append(Word(
                    text=w.word.strip(),
                    start=round(w.start, 3),
                    end=round(w.end, 3)
                ))

    return words


def get_audio_duration(audio_path: Path) -> float:
    """Get audio duration using ffprobe"""

    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    cmd = [
        "ffprobe", "-v", "quiet",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path)
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {result.stderr}")

    stdout = result.stdout.strip()
    if not stdout:
        raise RuntimeError(f"ffprobe returned empty duration for: {audio_path}")

    try:
        return float(stdout)
    except ValueError:
        raise RuntimeError(f"ffprobe returned invalid duration: {stdout}")


def generate_voice(
    text: str,
    output_dir: Path,
    name: str = "voice",
    voice: str = "amy"
) -> VoiceResult:
    """
    Full voice generation pipeline:
    1. Generate TTS audio
    2. Extract word timestamps
    3. Return structured result
    """

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    audio_path = output_dir / f"{name}.wav"

    # Generate audio
    print(f"Generating audio with Piper ({voice} voice)...")
    generate_audio(text, audio_path, voice)

    # Get timestamps
    print("Extracting word timestamps...")
    words = get_word_timestamps(audio_path)

    # Get duration
    duration = get_audio_duration(audio_path)

    result = VoiceResult(
        audio_path=str(audio_path),
        duration=round(duration, 3),
        words=words
    )

    # Save timestamps to JSON
    json_path = output_dir / f"{name}_timestamps.json"
    with open(json_path, 'w') as f:
        json.dump({
            "audio_path": result.audio_path,
            "duration": result.duration,
            "words": [asdict(w) for w in result.words]
        }, f, indent=2)

    print(f"Audio: {audio_path} ({duration:.2f}s)")
    print(f"Words: {len(words)} with timestamps")
    print(f"Saved: {json_path}")

    return result


if __name__ == "__main__":
    # Test
    test_script = """
    This is why your phone battery dies faster in the cold.
    Lithium ions move through liquid electrolyte.
    When it's cold, that liquid gets thick, like honey.
    The ions can't move as fast, so you get less power.
    At negative 20 degrees, you lose about 50 percent of your battery capacity.
    That's not damage. Warm it up, and it's back to normal.
    """

    output_dir = Path(__file__).parent / "output" / "test"
    result = generate_voice(test_script.strip(), output_dir, "test_script")

    print(f"\nFirst 10 words:")
    for w in result.words[:10]:
        print(f"  [{w.start:.2f}s - {w.end:.2f}s] {w.text}")
