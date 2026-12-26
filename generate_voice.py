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
from typing import List, Optional

from faster_whisper import WhisperModel

PROJECT_ROOT = Path(__file__).parent
CLONE_PYTHON = PROJECT_ROOT / "venv-chatterbox" / "bin" / "python"
CLONE_SCRIPT = PROJECT_ROOT / "clone_tts.py"
VOICE_PRINT = PROJECT_ROOT / "assets" / "voice" / "print" / "sirsote.wav"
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
    "SOC": "sock",
    "Kali": "cal-ee",
    "Ubuntu": "oo-boon-too",
    "Psychology": "sigh-cology",
    "uname": "you-name",
    "SirSote": "sir sote",
}


def apply_pronunciations(text: str) -> str:
    """Replace technical terms with phonetic spellings for TTS"""
    for term, pronunciation in PRONUNCIATIONS.items():
        # Use word boundary matching to avoid partial replacements
        text = re.sub(rf'\b{re.escape(term)}\b', pronunciation, text)
    return text


def _token_count(piece: str) -> int:
    return max(1, len(re.findall(r"\S+", piece)))


def overlay_script_words(script: str, heard: List["Word"]) -> List["Word"]:
    """Keep on-screen words as the script; TTS may have used phonetic spellings."""
    orig = re.findall(r"\S+", script)
    if not orig or not heard:
        return heard
    out: List[Word] = []
    heard_i = 0
    for token in orig:
        clean = re.sub(r"[^\w']", "", token)
        spoken = PRONUNCIATIONS.get(clean) or PRONUNCIATIONS.get(token) or token
        n = _token_count(spoken) if clean in PRONUNCIATIONS or token in PRONUNCIATIONS else 1
        chunk = heard[heard_i : heard_i + n]
        if not chunk:
            break
        out.append(Word(text=token, start=chunk[0].start, end=chunk[-1].end))
        heard_i += len(chunk)
    return out or heard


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


def clone_from_print(text: str, output_path: Path, print_path: Path = None) -> Path:
    """Speak `text` in the filed print via Chatterbox (separate venv)."""
    print_path = Path(print_path or VOICE_PRINT)
    if not print_path.exists():
        raise FileNotFoundError(
            f"Voice print not found: {print_path}. "
            "Put 10–120s of your speech there (see STACK.md / VOICE.md)."
        )
    if not CLONE_PYTHON.exists():
        raise RuntimeError(
            f"Chatterbox venv missing ({CLONE_PYTHON}). "
            "Create ~/scripts/agent-rick/venv-chatterbox and pip install chatterbox-tts"
        )
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")
    text = apply_pronunciations(text)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(CLONE_PYTHON),
        str(CLONE_SCRIPT),
        "--text",
        text,
        "--ref",
        str(print_path),
        "--out",
        str(output_path),
        "--device",
        "cpu",
        "--nano",
    ]
    print(f"Cloning voice with Chatterbox Turbo (CPU) from {print_path}...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not output_path.exists():
        raise RuntimeError(
            "Chatterbox clone failed:\n"
            f"{result.stdout[-1500:]}\n{result.stderr[-2000:]}"
        )
    print(result.stdout)
    return output_path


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


def normalize_recording(src: Path, dest: Path) -> Path:
    """Convert any common take (wav/mp3/m4a/ogg/webm) to mono 44.1 kHz PCM WAV."""
    src = Path(src)
    dest = Path(dest)
    if not src.exists():
        raise FileNotFoundError(f"Recording not found: {src}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(src),
        "-ac",
        "1",
        "-ar",
        "44100",
        "-c:a",
        "pcm_s16le",
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11",
        str(dest),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0 or not dest.exists():
        raise RuntimeError(f"ffmpeg normalize failed: {result.stderr[-800:]}")
    return dest


def get_word_timestamps(audio_path: Path, model_size: str = "tiny") -> List[Word]:
    """Extract word-level timestamps using faster-whisper"""

    model = WhisperModel(
        model_size, device="cpu", compute_type="int8", local_files_only=True
    )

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


def _save_voice_result(result: VoiceResult, output_dir: Path, name: str) -> VoiceResult:
    json_path = Path(output_dir) / f"{name}_timestamps.json"
    with open(json_path, "w") as f:
        json.dump(
            {
                "audio_path": result.audio_path,
                "duration": result.duration,
                "words": [asdict(w) for w in result.words],
            },
            f,
            indent=2,
        )
    print(f"Audio: {result.audio_path} ({result.duration:.2f}s)")
    print(f"Words: {len(result.words)} with timestamps")
    print(f"Saved: {json_path}")
    return result


def ingest_recording(
    recording_path: Path,
    output_dir: Path,
    name: str = "voice",
    model_size: str = "base",
) -> VoiceResult:
    """Skip Piper: normalize a human take and align words with Whisper."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_path = output_dir / f"{name}.wav"
    print(f"Using recorded voice: {recording_path}")
    normalize_recording(recording_path, audio_path)
    print(f"Extracting word timestamps (whisper {model_size})...")
    words = get_word_timestamps(audio_path, model_size=model_size)
    duration = get_audio_duration(audio_path)
    result = VoiceResult(
        audio_path=str(audio_path),
        duration=round(duration, 3),
        words=words,
    )
    return _save_voice_result(result, output_dir, name)


def generate_voice(
    text: str,
    output_dir: Path,
    name: str = "voice",
    voice: str = "amy",
    recording: Optional[Path] = None,
) -> VoiceResult:
    """
    Voice step: Piper TTS, or a human recording if `recording` is set.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if recording:
        result = ingest_recording(Path(recording), output_dir, name=name, model_size="base")
        if text and text.strip():
            result.words = overlay_script_words(text, result.words)
        return result

    audio_path = output_dir / f"{name}.wav"
    if voice in ("clone", "sirsote", "chatterbox"):
        clone_from_print(text, audio_path)
    else:
        print(f"Generating audio with Piper ({voice} voice)...")
        generate_audio(text, audio_path, voice)
    print("Extracting word timestamps...")
    words = overlay_script_words(text, get_word_timestamps(audio_path))
    duration = get_audio_duration(audio_path)
    result = VoiceResult(
        audio_path=str(audio_path),
        duration=round(duration, 3),
        words=words,
    )
    return _save_voice_result(result, output_dir, name)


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
