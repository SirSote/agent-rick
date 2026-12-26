#!/usr/bin/env python3
"""
AGENT RICK - Full Video Pipeline
Script → Voice → Word Alignment → Animated Captions → Motion Graphics → Video

This is the @rick.theengineer formula:
1. Script with hooks, setup, mechanism, payoff
2. TTS voiceover with word timestamps
3. Word-by-word animated captions (Remotion)
4. Motion graphics triggered by keywords (counters, diagrams)
5. Character layer
6. Final assembly with music/SFX
"""

import json
import subprocess
import re
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Optional, Tuple
import shutil

# Import our existing modules
from generate_voice import generate_voice
from generate_script import generate_script
from generate_video import generate_video


# Paths
PROJECT_ROOT = Path(__file__).parent
REMOTION_DIR = PROJECT_ROOT / "remotion"


@dataclass
class Word:
    """A word with its timing information"""
    text: str
    start: float
    end: float
    confidence: float = 1.0


@dataclass
class Scene:
    """A scene/visual element triggered by words"""
    type: str  # counter, diagram, steps, compare, title, text
    trigger_word: str  # Word that triggers this scene
    trigger_time: float = 0.0  # When to show (set by alignment)
    duration: float = 3.0  # How long to show
    data: dict = None  # Scene-specific data

    def __post_init__(self):
        if self.data is None:
            self.data = {}


# ============================================================================
# WORD ALIGNMENT - Get exact timestamps for every word
# ============================================================================

def align_words(audio_path: Path, model_size: str = "base") -> Tuple[List[Word], float]:
    from faster_whisper import WhisperModel

    print(f"  Aligning words with Whisper ({model_size})...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        str(audio_path),
        word_timestamps=True,
        language="en",
    )

    words = []
    for segment in segments:
        if segment.words:
            for word in segment.words:
                words.append(Word(
                    text=word.word.strip(),
                    start=word.start,
                    end=word.end,
                    confidence=word.probability
                ))

    duration = info.duration
    print(f"  Found {len(words)} words, duration: {duration:.1f}s")

    return words, duration


# ============================================================================
# SCENE DETECTION — markers first, heuristics as fallback
# ============================================================================

MARKER_RE = re.compile(
    r"\[(COUNTER|DIAGRAM|COMPARE|STEPS|TITLE|PAYOFF|NOTE|LOGO):\s*([^\]]*)\]",
    re.I,
)

INTRO_HOLD_S = 0
LOGO_HOLD_S = 2.5


def ensure_logo_marker(script: str) -> str:
    """Silent end card. Do not append spoken CTA after [LOGO:]."""
    body = script.rstrip()
    m = re.search(r"\[LOGO:[^\]]*\]", body, re.I)
    if m:
        body = body[: m.end()]
    else:
        body += "\n\n[LOGO:]"
    return body.strip() + "\n"


def pad_intro_silence(audio_path: Path, words: List[Word], seconds: float = INTRO_HOLD_S) -> float:
    """Hold picture + mute for a beat so the hook is not instant."""
    from generate_voice import get_audio_duration

    src = Path(audio_path)
    tmp = src.with_name(src.stem + ".intro" + src.suffix)
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=sample_rate,channels",
            "-of",
            "csv=p=0",
            str(src),
        ],
        capture_output=True,
        text=True,
    )
    rate, _, ch = (probe.stdout.strip() + ",1").partition(",")
    rate = rate.strip() or "24000"
    ch = (ch.strip() or "1").split(",")[0]
    layout = "stereo" if ch not in ("1", "mono") else "mono"
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-t",
            str(seconds),
            "-i",
            f"anullsrc=r={rate}:cl={layout}",
            "-i",
            str(src),
            "-filter_complex",
            "[0:a][1:a]concat=n=2:v=0:a=1[a]",
            "-map",
            "[a]",
            str(tmp),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Intro pad failed: {result.stderr}")
    tmp.replace(src)
    for word in words:
        word.start = round(word.start + seconds, 3)
        word.end = round(word.end + seconds, 3)
    print(f"  Intro hold {seconds:.1f}s (hook on screen, then VO)")
    return get_audio_duration(src)


def _wav_layout(src: Path) -> Tuple[str, str]:
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=sample_rate,channels",
            "-of",
            "csv=p=0",
            str(src),
        ],
        capture_output=True,
        text=True,
    )
    rate, _, ch = (probe.stdout.strip() + ",1").partition(",")
    rate = rate.strip() or "24000"
    ch = (ch.strip() or "1").split(",")[0]
    layout = "stereo" if ch not in ("1", "mono") else "mono"
    return rate, layout


def trim_to_last_word(audio_path: Path, words: List[Word], tail: float = 0.22) -> float:
    """Cut leftover clone after the last teaching word so the card is silent."""
    from generate_voice import get_audio_duration

    src = Path(audio_path)
    if not words:
        return get_audio_duration(src)
    end = max(0.4, words[-1].end + tail)
    tmp = src.with_name(src.stem + ".trim" + src.suffix)
    result = subprocess.run(
        ["ffmpeg", "-y", "-i", str(src), "-t", f"{end:.3f}", str(tmp)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Trim failed: {result.stderr}")
    tmp.replace(src)
    print(f"  Trim VO to {end:.2f}s (no pitch on the end card)")
    return get_audio_duration(src)


def pad_outro_silence(audio_path: Path, seconds: float = LOGO_HOLD_S) -> float:
    """Mute hold for the logo card."""
    from generate_voice import get_audio_duration

    src = Path(audio_path)
    tmp = src.with_name(src.stem + ".outro" + src.suffix)
    rate, layout = _wav_layout(src)
    result = subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(src),
            "-f",
            "lavfi",
            "-t",
            str(seconds),
            "-i",
            f"anullsrc=r={rate}:cl={layout}",
            "-filter_complex",
            "[0:a][1:a]concat=n=2:v=0:a=1[a]",
            "-map",
            "[a]",
            str(tmp),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Outro pad failed: {result.stderr}")
    tmp.replace(src)
    print(f"  Logo hold {seconds:.1f}s (silent card)")
    return get_audio_duration(src)


def split_script_markers(script: str) -> Tuple[str, List[dict]]:
    """Keep [COUNTER:] etc. for storyboard; return spoken text + marker list."""
    markers = []
    spoken_parts = []
    last = 0
    for match in MARKER_RE.finditer(script):
        spoken_parts.append(script[last:match.start()])
        preceding = re.findall(r"[A-Za-z0-9%]+", script[last:match.start()])
        payload = match.group(2).strip()
        trigger = preceding[-1] if preceding else (payload.split()[0] if payload.split() else "hook")
        markers.append(
            {
                "type": match.group(1).lower(),
                "payload": payload,
                "trigger": trigger,
            }
        )
        last = match.end()
    spoken_parts.append(script[last:])
    spoken = re.sub(r"[ \t]+", " ", "".join(spoken_parts))
    spoken = re.sub(r"\n{3,}", "\n\n", spoken).strip()
    return spoken, markers


NUM_WORD = {
    "0": "zero",
    "1": "one",
    "2": "two",
    "3": "three",
    "4": "four",
    "5": "five",
    "6": "six",
    "7": "seven",
    "8": "eight",
    "9": "nine",
    "10": "ten",
    "25": "twentyfive",
    "50": "fifty",
    "90": "ninety",
}


def _norm_word(text: str) -> str:
    return re.sub(r"[^a-z0-9%]", "", text.lower())


def find_word_time(words: List[Word], target: str, after: float = 0.0) -> Optional[float]:
    """Exact spoken-word time. Do not match 'A' inside 'megabytes'."""
    target_clean = _norm_word(target)
    if not target_clean:
        return None
    aliases = {target_clean, NUM_WORD.get(target_clean, "")}
    if target_clean == "percent":
        aliases.add("%")
    aliases.discard("")
    for word in words:
        if word.start < after - 0.02:
            continue
        wt = _norm_word(word.text)
        if not wt:
            continue
        if wt in aliases:
            return word.start
        if len(wt) >= 5 and len(target_clean) >= 5:
            if wt.startswith(target_clean) or target_clean.startswith(wt):
                return word.start
    return None


def _marker_anchors(kind: str, payload: str, preceding: str) -> List[str]:
    nums = re.findall(r"-?\d+", payload)
    labels = re.findall(r"[A-Za-z]{3,}", payload)
    if kind == "counter":
        parsed = _parse_counter_payload(payload)
        return [str(parsed.get("to", "")), "percent", preceding]
    if kind == "compare":
        return nums + labels + [preceding]
    if kind == "diagram":
        nodes = [n.strip() for n in re.split(r"\s*(?:→|->|>|,|\|)\s*", payload) if n.strip()]
        node_words: List[str] = []
        for node in nodes:
            node_words.extend(re.findall(r"[A-Za-z0-9]+", node))
        return node_words[:1] + nums + [preceding] + node_words[1:]
    if kind == "steps":
        return ["first", "then", preceding]
    if kind == "note":
        stop = {"the", "your", "this", "that", "a", "an", "and", "for", "from"}
        return [w for w in labels if w.lower() not in stop] + [preceding]
    return [preceding]


def _first_hit(words: List[Word], candidates: List[str], after: float) -> Tuple[Optional[float], str]:
    for cand in candidates:
        if not cand:
            continue
        t = find_word_time(words, cand, after=after)
        if t is not None:
            return t, cand
    return None, candidates[0] if candidates else ""


def _node_delays(nodes: List[str], words: List[Word], start: float) -> List[float]:
    delays = []
    cursor = start
    for i, node in enumerate(nodes):
        t = None
        for bit in re.findall(r"[A-Za-z0-9]+", node):
            t = find_word_time(words, bit, after=cursor - 0.05)
            if t is not None:
                break
        min_t = start if not delays else start + delays[-1] + 0.28
        if t is None:
            t = min_t
        t = max(t, min_t)
        delays.append(round(max(0.0, t - start), 3))
        cursor = t
    return delays


def _last_sentence_start(words: List[Word]) -> Tuple[float, str]:
    if not words:
        return 0.0, ""
    idx = 0
    for i, word in enumerate(words[:-1]):
        if re.search(r"[.!?]$", word.text):
            idx = i + 1
    if words[-1].start - words[idx].start > 8:
        idx = max(idx, len(words) - 8)
    text = " ".join(w.text for w in words[idx:])
    return words[idx].start, text[:90]


def _pack_scene_windows(scenes: List[Scene], total: float) -> None:
    """Hold each graphic until the next one so the middle of the frame stays full."""
    if not scenes:
        return
    ordered = sorted(scenes, key=lambda s: s.trigger_time)
    for i, scene in enumerate(ordered):
        nxt = ordered[i + 1].trigger_time if i + 1 < len(ordered) else total
        hold = max(0.9, nxt - scene.trigger_time - 0.08)
        if scene.type == "logo":
            scene.duration = max(2.4, total - scene.trigger_time)
        elif scene.type == "payoff":
            scene.duration = hold
        elif scene.type == "counter":
            scene.duration = hold
            scene.data["count_duration"] = min(1.15, max(0.7, hold * 0.2))
        else:
            scene.duration = max(hold if scene.type == "title" else scene.duration, hold)


def _parse_counter_payload(payload: str) -> dict:
    m = re.search(
        r"(-?\d+)\s*(?:to|-)\s*(-?\d+)\s*(%|x|°|MB|ms)?",
        payload,
        re.I,
    )
    if m:
        suffix = m.group(3) or ""
        return {"from": int(m.group(1)), "to": int(m.group(2)), "suffix": suffix, "label": ""}
    m = re.search(r"(-?\d+)\s*(%|x|MB)?", payload, re.I)
    if m:
        return {"from": 0, "to": int(m.group(1)), "suffix": m.group(2) or "", "label": ""}
    return {"from": 0, "to": 10, "suffix": "", "label": payload[:24]}


def _parse_compare_payload(payload: str) -> dict:
    parts = re.split(r"\s+(?:vs\.?|versus)\s+", payload, maxsplit=1, flags=re.I)
    if len(parts) != 2:
        return {
            "left": {"label": payload[:18], "value": ""},
            "right": {"label": "B", "value": ""},
        }

    def split_label_value(side: str) -> dict:
        side = side.strip()
        m = re.match(r"(.+?)\s+(\d+\s*(?:MB|%|x|ms)?)$", side, re.I)
        if m:
            return {"label": m.group(1).strip()[:24], "value": m.group(2).strip()}
        bits = side.rsplit(" ", 1)
        if len(bits) == 2 and re.search(r"\d", bits[1]):
            return {"label": bits[0][:24], "value": bits[1]}
        return {"label": side[:24], "value": ""}

    return {"left": split_label_value(parts[0]), "right": split_label_value(parts[1])}


def _scenes_from_markers(markers: List[dict], words: List[Word]) -> List[Scene]:
    scenes = []
    last_t = 0.0
    for marker in markers:
        kind = marker["type"]
        payload = marker["payload"]
        t, hit = _first_hit(words, _marker_anchors(kind, payload, marker["trigger"]), last_t)
        if t is None:
            t = last_t + 0.35
            hit = marker["trigger"]
        if t < last_t:
            t = last_t + 0.05
        if kind == "counter":
            data = _parse_counter_payload(payload)
            scenes.append(
                Scene(
                    type="counter",
                    trigger_word=hit,
                    trigger_time=t,
                    duration=2.6,
                    data=data,
                )
            )
        elif kind == "diagram":
            nodes = [n.strip() for n in re.split(r"\s*(?:→|->|>|,|\|)\s*", payload) if n.strip()][:5]
            if not nodes:
                nodes = [payload[:18]]
            scenes.append(
                Scene(
                    type="diagram",
                    trigger_word=hit,
                    trigger_time=t,
                    duration=3.4,
                    data={
                        "nodes": nodes,
                        "node_at": _node_delays(nodes, words, t),
                    },
                )
            )
        elif kind == "compare":
            data = _parse_compare_payload(payload)
            right_num = re.findall(r"\d+", payload)
            reveal = None
            if len(right_num) >= 2:
                reveal = find_word_time(words, right_num[1], after=t + 0.05)
            if reveal is not None:
                data["reveal_right"] = round(reveal, 3)
            scenes.append(
                Scene(
                    type="compare",
                    trigger_word=hit,
                    trigger_time=t,
                    duration=3.2,
                    data=data,
                )
            )
        elif kind == "steps":
            items = [n.strip() for n in re.split(r"\s*\|\s*", payload) if n.strip()]
            scenes.append(
                Scene(
                    type="steps",
                    trigger_word=hit,
                    trigger_time=t,
                    duration=min(6.0, 1.3 * max(len(items), 1)),
                    data={"items": items[:5]},
                )
            )
        elif kind == "title":
            scenes.append(
                Scene(
                    type="title",
                    trigger_word=hit,
                    trigger_time=0.0,
                    duration=2.6,
                    data={"text": payload[:80]},
                )
            )
        elif kind == "payoff":
            scenes.append(
                Scene(
                    type="payoff",
                    trigger_word=hit,
                    trigger_time=t,
                    duration=2.8,
                    data={"text": payload[:90]},
                )
            )
        elif kind == "note":
            scenes.append(
                Scene(
                    type="note",
                    trigger_word=hit,
                    trigger_time=t,
                    duration=2.4,
                    data={"text": payload[:80]},
                )
            )
        elif kind == "logo":
            scenes.append(
                Scene(
                    type="logo",
                    trigger_word=hit,
                    trigger_time=t,
                    duration=2.5,
                    data={"text": payload or "SIRSOTE"},
                )
            )
        last_t = t
    return scenes


def _heuristic_scenes(script: str, words: List[Word]) -> List[Scene]:
    """Fallback when the script has no [COUNTER:] / [DIAGRAM:] markers."""
    scenes = []
    for match in re.finditer(r"(\d+)\s*(?:percent|%)", script.lower()):
        value = int(match.group(1))
        trigger_time = find_word_time(words, match.group(1))
        if trigger_time is not None:
            scenes.append(
                Scene(
                    type="counter",
                    trigger_word=match.group(1),
                    trigger_time=trigger_time,
                    duration=2.0,
                    data={"from": 0, "to": value, "suffix": "%", "label": "capacity"},
                )
            )

    for match in re.finditer(r"\b(\d{2,})\b", script):
        value = int(match.group(1))
        if 10 < value < 1000:
            trigger_time = find_word_time(words, match.group(1))
            if trigger_time is not None:
                existing = [s for s in scenes if abs(s.trigger_time - trigger_time) < 0.5]
                if not existing:
                    scenes.append(
                        Scene(
                            type="counter",
                            trigger_word=match.group(1),
                            trigger_time=trigger_time,
                            duration=1.5,
                            data={"from": 0, "to": value, "suffix": ""},
                        )
                    )

    vs = re.search(
        r"([A-Za-z][A-Za-z0-9 /+-]{1,24})\s+(?:vs\.?|versus)\s+([A-Za-z][A-Za-z0-9 /+-]{1,24})",
        script,
        re.I,
    )
    if vs:
        trigger_time = find_word_time(words, vs.group(1).split()[0]) or 8.0
        scenes.append(
            Scene(
                type="compare",
                trigger_word=vs.group(1).strip(),
                trigger_time=trigger_time,
                duration=3.2,
                data={
                    "left": {"label": vs.group(1).strip()[:24], "value": ""},
                    "right": {"label": vs.group(2).strip()[:24], "value": ""},
                },
            )
        )

    step_words = re.findall(
        r"(?:first|then|finally|next)[,:]?\s+([^.!?\n]{8,60})",
        script,
        flags=re.I,
    )
    if len(step_words) >= 2:
        t = find_word_time(words, "first") or find_word_time(words, "then") or 10.0
        scenes.append(
            Scene(
                type="steps",
                trigger_word="first",
                trigger_time=t,
                duration=min(6.0, 1.2 * len(step_words)),
                data={"items": [s.strip() for s in step_words[:5]]},
            )
        )

    flow = re.search(
        r"(?:hits?|goes to|through)\s+the\s+(\w+).*?\bthen\b.*?(\w+)",
        script,
        flags=re.I | re.S,
    )
    if flow:
        t = find_word_time(words, flow.group(1)) or 12.0
        scenes.append(
            Scene(
                type="diagram",
                trigger_word=flow.group(1),
                trigger_time=t,
                duration=3.5,
                data={"nodes": [flow.group(1).title(), "Then", flow.group(2).title()]},
            )
        )
    return scenes


def detect_scenes(script: str, words: List[Word]) -> List[Scene]:
    """Markers in the script are the storyboard. Regex heuristics fill gaps."""
    spoken, markers = split_script_markers(script)
    scenes = _scenes_from_markers(markers, words)
    types = {s.type for s in scenes}
    if "counter" not in types or not ({"diagram", "compare", "steps"} & types):
        for extra in _heuristic_scenes(spoken, words):
            if extra.type in types and extra.type != "counter":
                continue
            if extra.type == "counter" and "counter" in types:
                continue
            scenes.append(extra)
            types.add(extra.type)

    first_line = spoken.strip().split("\n")[0].strip()
    if first_line and "title" not in types:
        scenes.insert(
            0,
            Scene(
                type="title",
                trigger_word=first_line.split()[0] if first_line.split() else "hook",
                trigger_time=0.0,
                duration=2.6,
                data={"text": first_line[:80]},
            ),
        )

    if "payoff" not in types and words and "logo" not in types:
        t, text = _last_sentence_start(words)
        scenes.append(
            Scene(
                type="payoff",
                trigger_word=text.split()[0] if text.split() else words[-1].text,
                trigger_time=t,
                duration=2.6,
                data={"text": text},
            )
        )
    if words:
        last_end = words[-1].end
        logo_t = last_end + 0.12
        logos = [s for s in scenes if s.type == "logo"]
        if logos:
            keeper = min(logos, key=lambda s: s.trigger_time)
            scenes[:] = [s for s in scenes if s.type != "logo" or s is keeper]
            keeper.trigger_time = logo_t
            keeper.duration = LOGO_HOLD_S
            total = logo_t + LOGO_HOLD_S
        else:
            scenes.append(
                Scene(
                    type="logo",
                    trigger_word="sirsote",
                    trigger_time=logo_t,
                    duration=LOGO_HOLD_S,
                    data={"text": "SIRSOTE"},
                )
            )
            total = logo_t + LOGO_HOLD_S
    else:
        total = 30.0
    _pack_scene_windows(scenes, total)
    return scenes


# ============================================================================
# REMOTION RENDERING
# ============================================================================

def render_with_remotion(
    audio_path: Path,
    words: List[Word],
    scenes: List[Scene],
    duration: float,
    output_path: Path,
    extra_props: Optional[dict] = None,
    composition: str = "RickVideo",
) -> Path:
    """
    Render video using Remotion for high-quality motion graphics
    """
    remotion_public = REMOTION_DIR / "public"
    remotion_public.mkdir(exist_ok=True)
    audio_dest = remotion_public / "audio.wav"
    shutil.copy(audio_path, audio_dest)

    assets = PROJECT_ROOT / "assets"
    for rel in ("music/bed.wav", "sfx/hit.wav", "sfx/whoosh.wav"):
        src = assets / rel
        if src.exists():
            dest = remotion_public / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(src, dest)
    fonts_src = assets / "fonts"
    fonts_dest = remotion_public / "fonts"
    if fonts_src.exists():
        fonts_dest.mkdir(parents=True, exist_ok=True)
        for font in fonts_src.glob("*.ttf"):
            shutil.copy(font, fonts_dest / font.name)

    extra_props = extra_props or {}
    props = {
        "audioUrl": "audio.wav",
        "words": [asdict(w) for w in words],
        "scenes": [asdict(s) for s in scenes],
        "showCharacter": True,
        "showScanlines": True,
        "captionStyle": "tiktok",
        "musicUrl": "",
        "sfxHitUrl": "",
        "story": extra_props.get("story", "lab"),
        "labKey": extra_props.get("labKey", "lab"),
    }

    # Write props to temp file
    props_file = output_path.parent / "remotion_props.json"
    with open(props_file, "w") as f:
        json.dump(props, f, indent=2)

    print(f"  Rendering with Remotion ({duration:.1f}s)...")

    # nice 12: leave headroom so the 3700X does not sit at 100% and thermal-trip.
    cmd = [
        "nice",
        "-n",
        "12",
        "node",
        str(REMOTION_DIR / "render.js"),
        "--props", str(props_file),
        "--output", str(output_path),
        "--duration", str(duration),
        "--composition", composition,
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

    # Cleanup temp audio
    audio_dest.unlink(missing_ok=True)

    if not output_path.exists():
        raise RuntimeError(f"Video was not created: {output_path}")

    return output_path


# ============================================================================
# MAIN PIPELINE
# ============================================================================

def run_rick_pipeline(
    topic: str = None,
    script: str = None,
    output_dir: Path = None,
    voice: str = "amy",
    use_remotion: bool = True,
    title: str = None,
    recording: Path = None,
) -> Path:
    """
    Full rick-style video pipeline:
    1. Generate/use script
    2. Generate voice
    3. Align words
    4. Detect scenes
    5. Render video with Remotion
    """

    # Setup output
    if output_dir is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path(__file__).parent / "output" / f"rick_{timestamp}"
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("AGENT RICK - Video Generation Pipeline")
    print("=" * 60)

    # Step 1: Get script (markers stay for detect_scenes; VO gets spoken-only)
    if script is None and topic:
        print(f"\n[1/5] Generating script for: {topic}")
        result = generate_script(topic)
        script = result.script
        title = title or result.title
        print(f"  Generated: {title}")
    elif script:
        title = title or "custom_video"
    else:
        script = EXAMPLE_SCRIPTS["battery"]
        title = title or "battery"

    script = ensure_logo_marker(script)
    spoken, _markers = split_script_markers(script)
    print(f"  Title: {title}")
    print(f"  Script: {len(spoken)} chars spoken, {len(_markers)} markers")

    # Save script
    script_file = output_dir / f"{title}_script.txt"
    with open(script_file, "w") as f:
        f.write(script)

    # Step 2: Voice (Piper, or your take via --audio)
    if recording:
        print(f"\n[2/5] Using recorded voice ({recording})...")
        voice_result = generate_voice(
            text=spoken,
            output_dir=output_dir,
            name=title,
            voice="human",
            recording=Path(recording),
        )
    else:
        print(f"\n[2/5] Generating voice ({voice})...")
        voice_result = generate_voice(
            text=spoken,
            output_dir=output_dir,
            name=title,
            voice=voice,
        )
    audio_path = voice_result.audio_path
    duration = voice_result.duration

    # Step 3: Word times (Piper path already ran Whisper — do not run it twice)
    print(f"\n[3/5] Using word timestamps from voice step...")
    words = [
        Word(text=w.text, start=w.start, end=w.end, confidence=1.0)
        for w in voice_result.words
    ]
    if not words:
        words, _ = align_words(audio_path)

    if INTRO_HOLD_S > 0:
        duration = pad_intro_silence(Path(audio_path), words, INTRO_HOLD_S)
    # Jpeg-night: do not trim/pad the clone. Hits and silence were making VO feel dead.
    audio_path = Path(audio_path)

    words_file = output_dir / f"{title}_words.json"
    with open(words_file, "w") as f:
        json.dump([asdict(w) for w in words], f, indent=2)

    # Step 4: Detect scenes
    print(f"\n[4/5] Detecting scenes...")
    scenes = detect_scenes(script, words)
    print(f"  Found {len(scenes)} scene triggers")
    if scenes:
        duration = max(duration, max(s.trigger_time + s.duration for s in scenes))

    # Save scenes
    scenes_file = output_dir / f"{title}_scenes.json"
    with open(scenes_file, "w") as f:
        json.dump([asdict(s) for s in scenes], f, indent=2)

    # Step 5: Render video
    print(f"\n[5/5] Rendering video...")
    final_video = output_dir / f"{title}.mp4"

    if use_remotion:
        render_with_remotion(
            audio_path=audio_path,
            words=words,
            scenes=scenes,
            duration=duration,
            output_path=final_video,
            extra_props={"story": "lab", "labKey": title or "lab"},
            composition="RickVideo",
        )
    else:
        print("  Using FFmpeg fallback (captions only)...")
        generate_video(
            audio_path=audio_path,
            duration=duration,
            words=words,
            output_path=final_video,
        )

    print("\n" + "=" * 60)
    print("COMPLETE!")
    print("=" * 60)
    print(f"Video: {final_video}")
    print(f"Duration: {duration:.1f}s")
    print(f"Words: {len(words)}")
    print(f"Scenes: {len(scenes)}")
    print(f"\nPlay: vlc {final_video}")

    return final_video


# Example scripts for testing
EXAMPLE_SCRIPTS = {
    "battery": """
This is why your phone battery dies faster in the cold.
Lithium ions move through a liquid electrolyte inside your battery.
[DIAGRAM: Ions → Electrolyte → Power]
When temperatures drop, that liquid gets thick, like cold honey.
The ions can't flow as fast, so you get less power output.
At negative 20 degrees, you can lose up to 50 percent [COUNTER: 0 to 50%] capacity.
But here's the thing. It's not permanent damage.
Warm your phone back up, and the battery returns to normal.
    """.strip(),

    "cache": """
This is why apps load instantly the second time you open them.
The first time you visit a website, your browser downloads everything.
Images, scripts, fonts, the whole page.
But it also saves copies in a hidden folder called the cache.
[STEPS: Download | Save cache | Load local]
Next time you visit, your browser checks the cache first.
If the files haven't changed, it loads them locally.
That's 10 times [COUNTER: 0 to 10x] faster than downloading again.
Your browser is basically time traveling to the past version it already has.
[DIAGRAM: Browser → Cache → Instant page]
    """.strip(),

    "jpeg": """
Ever wonder why JPEG files are so small?
A raw photo from your camera is about 25 megabytes.
[COMPARE: RAW 25 MB vs JPEG 2 MB]
The same image as a JPEG? Maybe 2 megabytes.
Here's the trick. JPEG throws away data your eyes won't notice.
[NOTE: eyes skip this data]
It groups pixels into 8 by 8 blocks.
[DIAGRAM: Pixels → 8x8 blocks → Drop noise]
Then it removes tiny color variations humans can't perceive.
[NOTE: chroma gets thrown away]
You lose about 90 percent [COUNTER: 0 to 90%] of the original data.
But your brain fills in the gaps, so the image still looks sharp.
[NOTE: brain fills the gaps]
It's compression through psychology.
    """.strip(),
}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Agent Rick Video Pipeline")
    parser.add_argument("--topic", "-t", help="Generate script from topic using AI")
    parser.add_argument("--script", "-s", help="Script text or name of example (battery, cache, jpeg)")
    parser.add_argument("--file", "-f", help="Path to script file")
    parser.add_argument("--voice", "-v", default="amy", choices=["amy", "lessac", "clone"], help="amy/lessac = Piper layout; clone = Chatterbox + your print")
    parser.add_argument("--audio", "-a", help="Your recorded narration (wav/mp3/m4a). Skips Piper.")
    parser.add_argument("--dump-script", metavar="NAME", help="Print spoken lines for recording (battery|cache|jpeg) and exit")
    parser.add_argument("--output", "-o", help="Output directory")
    parser.add_argument("--list", "-l", action="store_true", help="List example scripts")
    parser.add_argument("--no-remotion", action="store_true", help="Use basic FFmpeg instead of Remotion")

    args = parser.parse_args()

    if args.dump_script:
        if args.dump_script not in EXAMPLE_SCRIPTS:
            print(f"Unknown script: {args.dump_script}. Try: {', '.join(EXAMPLE_SCRIPTS)}")
            exit(1)
        spoken, markers = split_script_markers(EXAMPLE_SCRIPTS[args.dump_script])
        print(spoken)
        print("\n---")
        print(f"(Do not read markers. {len(markers)} overlays will time off this take.)")
        exit(0)

    if args.list:
        print("Available example scripts:")
        for name, script in EXAMPLE_SCRIPTS.items():
            first_line = script.strip().split('\n')[0]
            print(f"  {name}: {first_line[:50]}...")
        exit(0)

    script = None
    title = None
    if args.file:
        with open(args.file) as f:
            script = f.read()
        title = Path(args.file).stem
    elif args.script:
        if args.script in EXAMPLE_SCRIPTS:
            script = EXAMPLE_SCRIPTS[args.script]
            title = args.script
        else:
            script = args.script

    recording = Path(args.audio).expanduser() if args.audio else None
    if recording and not recording.exists():
        raise SystemExit(f"Recording not found: {recording}")
    if recording and script is None and not args.topic:
        raise SystemExit("Pass --script jpeg (or --file) with --audio so overlays match what you read.")

    run_rick_pipeline(
        topic=args.topic,
        script=script,
        output_dir=Path(args.output) if args.output else None,
        voice=args.voice,
        use_remotion=not args.no_remotion,
        title=title,
        recording=recording,
    )
