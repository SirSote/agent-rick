#!/usr/bin/env python3
"""
Agent Rick - Script Generation
Generates video scripts from topics using AI (OpenRouter Claude or local Ollama)
"""

import json
import re
import requests
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, List, Dict, Any

from config import (
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
    OLLAMA_URL,
    OLLAMA_MODEL,
    PROMPTS_DIR,
)


@dataclass
class ScriptResult:
    title: str
    hook: str
    script: str
    scenes: List[Dict[str, Any]]
    duration_estimate: int
    raw_response: str


def load_prompt_template(simple: bool = False) -> str:
    """Load the script generation prompt template"""
    if simple:
        prompt_file = PROMPTS_DIR / "simple_script_prompt.txt"
    else:
        prompt_file = PROMPTS_DIR / "script_prompt.txt"

    if not prompt_file.exists():
        raise FileNotFoundError(f"Prompt template not found: {prompt_file}")
    return prompt_file.read_text()


def extract_json_from_response(text: str) -> dict:
    """Extract JSON object from LLM response (handles markdown code blocks)"""
    # Try to find JSON in code blocks first
    json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', text, re.DOTALL)
    if json_match:
        return json.loads(json_match.group(1))

    # Try to find raw JSON object
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError("No valid JSON found in response")


def extract_script_from_plain_text(text: str) -> dict:
    """Fallback: extract spoken script from plain text response"""
    # Remove stage directions like [Scene: ...] and (V.O.)
    script = re.sub(r'\[.*?\]', '', text)
    script = re.sub(r'\(.*?\)', '', text)
    script = re.sub(r'Narrator:', '', script)

    # Extract lines that look like spoken dialogue
    lines = []
    for line in script.split('\n'):
        line = line.strip()
        # Skip empty lines and scene descriptions
        if not line or line.startswith('[') or line.startswith('#'):
            continue
        # Skip very short lines
        if len(line) < 20:
            continue
        lines.append(line)

    # Join and clean up
    script_text = ' '.join(lines)
    script_text = re.sub(r'\s+', ' ', script_text).strip()

    # Truncate to ~60 seconds worth of speech (~150 words)
    words = script_text.split()
    if len(words) > 160:
        words = words[:150]
        script_text = ' '.join(words)

    return {
        "title": "Generated Script",
        "hook": script_text.split('.')[0] if '.' in script_text else script_text[:50],
        "script": script_text,
        "scenes": [],
        "duration_estimate": len(script_text.split()) * 60 // 150
    }


def generate_with_openrouter(prompt: str) -> str:
    """Generate script using OpenRouter (Claude)"""
    if not OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY not set")

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": OPENROUTER_MODEL,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 2000,
        },
        timeout=60
    )

    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"]


def generate_with_ollama(prompt: str) -> str:
    """Generate script using local Ollama"""
    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
            }
        },
        timeout=300
    )

    response.raise_for_status()
    data = response.json()

    return data["response"]


def generate_script(
    topic: str,
    use_openrouter: bool = True,
    use_ollama: bool = True
) -> ScriptResult:
    """
    Generate a video script from a topic.

    Args:
        topic: The topic to generate a script about
        use_openrouter: Try OpenRouter first if API key available
        use_ollama: Fall back to Ollama if OpenRouter fails

    Returns:
        ScriptResult with title, hook, script text, and scene data
    """

    if not topic or not topic.strip():
        raise ValueError("Topic cannot be empty")

    raw_response = None
    last_error = None
    used_simple_prompt = False

    # Try OpenRouter first (uses full JSON prompt)
    if use_openrouter and OPENROUTER_API_KEY:
        try:
            template = load_prompt_template(simple=False)
            prompt = template.replace("{topic}", topic.strip())
            print(f"Generating script with OpenRouter ({OPENROUTER_MODEL})...")
            raw_response = generate_with_openrouter(prompt)
        except Exception as e:
            print(f"OpenRouter failed: {e}")
            last_error = e

    # Fall back to Ollama (uses simple prompt for smaller models)
    if raw_response is None and use_ollama:
        try:
            template = load_prompt_template(simple=True)
            prompt = template.replace("{topic}", topic.strip())
            print(f"Generating script with Ollama ({OLLAMA_MODEL})...")
            raw_response = generate_with_ollama(prompt)
            used_simple_prompt = True
        except Exception as e:
            print(f"Ollama failed: {e}")
            last_error = e

    if raw_response is None:
        raise RuntimeError(f"All AI backends failed. Last error: {last_error}")

    # Parse response
    if used_simple_prompt:
        # Simple prompt returns plain text
        data = extract_script_from_plain_text(raw_response)
    else:
        try:
            data = extract_json_from_response(raw_response)
        except (json.JSONDecodeError, ValueError):
            # Fallback: extract script from plain text
            print("JSON parsing failed, extracting script from plain text...")
            data = extract_script_from_plain_text(raw_response)

    # Extract script text (remove visual markers for TTS)
    script_text = data.get("script", "")
    script_text = re.sub(r'\[COUNTER:.*?\]', '', script_text)
    script_text = re.sub(r'\[DIAGRAM:.*?\]', '', script_text)
    script_text = re.sub(r'\[COMPARE:.*?\]', '', script_text)
    script_text = re.sub(r'\s+', ' ', script_text).strip()

    return ScriptResult(
        title=data.get("title", topic),
        hook=data.get("hook", ""),
        script=script_text,
        scenes=data.get("scenes", []),
        duration_estimate=int(data.get("duration_estimate", 60)),
        raw_response=raw_response
    )


def main():
    """CLI interface for script generation"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate video scripts from topics")
    parser.add_argument("topic", nargs="?", help="Topic to generate script about")
    parser.add_argument("--openrouter-only", action="store_true", help="Only use OpenRouter")
    parser.add_argument("--ollama-only", action="store_true", help="Only use Ollama")
    parser.add_argument("--raw", action="store_true", help="Print raw AI response")

    args = parser.parse_args()

    if not args.topic:
        # Interactive mode
        print("Enter a topic (or 'quit' to exit):")
        topic = input("> ").strip()
        if topic.lower() == 'quit':
            return
    else:
        topic = args.topic

    use_openrouter = not args.ollama_only
    use_ollama = not args.openrouter_only

    try:
        result = generate_script(topic, use_openrouter=use_openrouter, use_ollama=use_ollama)

        print("\n" + "=" * 50)
        print(f"TITLE: {result.title}")
        print("=" * 50)
        print(f"\nHOOK: {result.hook}")
        print(f"\nSCRIPT ({result.duration_estimate}s estimate):\n")
        print(result.script)
        print(f"\nSCENES: {len(result.scenes)}")

        if args.raw:
            print("\n" + "-" * 50)
            print("RAW RESPONSE:")
            print(result.raw_response)

    except Exception as e:
        print(f"Error: {e}")
        return 1


if __name__ == "__main__":
    main()
