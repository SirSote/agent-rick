"""
Agent Rick - Configuration
AI Motion Graphics Video Generator
"""

import os
from pathlib import Path

# Paths
PROJECT_ROOT = Path(__file__).parent
ASSETS_DIR = PROJECT_ROOT / "assets"
OUTPUT_DIR = PROJECT_ROOT / "output"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

# Piper TTS
PIPER_ENV = Path.home() / "piper-env"
PIPER_VOICES = Path.home() / "piper-voices"
PIPER_VOICE_DEFAULT = PIPER_VOICES / "en_US-amy-medium.onnx"
PIPER_VOICE_MALE = PIPER_VOICES / "en_US-lessac-medium.onnx"

# ComfyUI
COMFYUI_URL = os.getenv("COMFYUI_URL", "http://localhost:8188")

# Ollama
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = "tinyllama"  # or "llama3.2:3b", "llama3.1:8b"

# OpenRouter (Claude)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = "anthropic/claude-opus-4-5"

# Mixpost
MIXPOST_URL = os.getenv("MIXPOST_URL", "http://localhost:9000")

# Video Settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920  # 9:16 vertical
VIDEO_FPS = 30

# SirSote Style
COLORS = {
    "primary": "#00FF41",    # Matrix green
    "secondary": "#0D0D0D",  # Deep black
    "accent": "#FF3366",     # Hot pink
    "text": "#FFFFFF",       # White
    "bg": "#000000",         # Black
}

FONTS = {
    "headline": "JetBrains Mono",
    "body": "Inter",
    "mono": "Fira Code",
}

# Content Settings
MAX_VIDEO_DURATION = 60  # seconds
WORDS_PER_MINUTE = 150   # TTS speed estimate
