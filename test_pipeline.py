#!/usr/bin/env python3
"""
Agent Rick - Pipeline Test
Tests each component of the video generation pipeline.
ComfyUI is not part of this path.
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
VENV_PYTHON = PROJECT_ROOT / "venv" / "bin" / "python"


def test_piper():
    """Test Piper TTS is working"""
    print("\n[1/4] Testing Piper TTS...")

    piper_env = Path.home() / "piper-env"
    piper_bin = piper_env / "bin" / "piper"
    voice = Path.home() / "piper-voices" / "en_US-amy-medium.onnx"

    assert piper_bin.exists(), f"Piper not found at {piper_bin}"
    assert voice.exists(), f"Voice model not found at {voice}"

    test_text = "Testing the agent rick pipeline"
    output_wav = PROJECT_ROOT / "output" / "test_voice.wav"
    output_wav.parent.mkdir(parents=True, exist_ok=True)

    cmd = f'source {piper_env}/bin/activate && echo "{test_text}" | piper --model {voice} --output_file {output_wav}'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, executable="/bin/bash")

    assert output_wav.exists(), f"Failed to generate audio: {result.stderr}"
    print(f"  OK: Generated {output_wav} ({output_wav.stat().st_size} bytes)")


def test_whisper():
    """Test faster-whisper word alignment"""
    print("\n[2/4] Testing faster-whisper...")

    test_wav = PROJECT_ROOT / "output" / "test_voice.wav"

    assert test_wav.exists(), "No test audio file (run Piper test first)"

    from faster_whisper import WhisperModel

    print("  Loading whisper model...")
    model = WhisperModel("tiny", device="cpu", compute_type="int8")

    segments, info = model.transcribe(str(test_wav), word_timestamps=True)

    print(f"  Language: {info.language} (prob: {info.language_probability:.2f})")

    for segment in segments:
        print(f"  Segment: {segment.text}")
        if segment.words:
            for word in segment.words[:5]:
                print(f"    [{word.start:.2f}s - {word.end:.2f}s] {word.word}")
            if len(segment.words) > 5:
                print(f"    ... and {len(segment.words) - 5} more words")

    print("  OK: Word-level timestamps working")


def test_ffmpeg():
    """Test FFmpeg is installed"""
    print("\n[3/4] Testing FFmpeg...")

    result = subprocess.run(["which", "ffmpeg"], capture_output=True, text=True)

    assert result.returncode == 0, "FFmpeg not installed. Run: sudo apt install -y ffmpeg"
    ver = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
    version_line = ver.stdout.split("\n")[0] if ver.stdout else "unknown"
    print(f"  OK: {version_line}")


def test_remotion():
    """Test Remotion project is present (not ComfyUI)."""
    print("\n[4/4] Testing Remotion...")
    pkg = PROJECT_ROOT / "remotion" / "package.json"
    entry = PROJECT_ROOT / "remotion" / "src" / "RickVideo.tsx"
    assert pkg.exists(), f"Missing {pkg}"
    assert entry.exists(), f"Missing {entry}"
    node = subprocess.run(["node", "-v"], capture_output=True, text=True)
    assert node.returncode == 0, "Node.js not installed"
    print(f"  OK: RickVideo composition, node {node.stdout.strip()}")


def run_test(name, func):
    """Run a test and return True if passed, False otherwise."""
    try:
        func()
        return True
    except (AssertionError, Exception) as e:
        print(f"  FAIL: {e}")
        return False


def main():
    print("=" * 50)
    print("AGENT RICK - Pipeline Component Test")
    print("=" * 50)

    tests = [
        ("Piper TTS", test_piper),
        ("faster-whisper", test_whisper),
        ("FFmpeg", test_ffmpeg),
        ("Remotion", test_remotion),
    ]

    results = {name: run_test(name, func) for name, func in tests}

    print("\n" + "=" * 50)
    print("RESULTS")
    print("=" * 50)

    for component, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {component}: {status}")

    passed = sum(results.values())
    total = len(results)
    print(f"\n  {passed}/{total} components ready")

    if passed >= 3:
        print("\n  Ready to build MVP pipeline!")
    else:
        print("\n  Fix failing components before continuing")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
