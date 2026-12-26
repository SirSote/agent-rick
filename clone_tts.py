#!/usr/bin/env python3
"""Local zero-shot clone: Chatterbox Nano (CPU) + a filed voice print. No SaaS."""

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    parser.add_argument("--ref", required=True, help="Voice print wav")
    parser.add_argument("--out", required=True)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--nano", action="store_true", help="ignored on chatterbox-tts 0.1.7")
    args = parser.parse_args()

    ref = Path(args.ref)
    out = Path(args.out)
    if not ref.exists():
        raise SystemExit(f"Voice print missing: {ref}")
    out.parent.mkdir(parents=True, exist_ok=True)

    # perth's implicit net is optional; DummyWatermarker keeps generate() working offline.
    import perth
    if perth.PerthImplicitWatermarker is None:
        perth.PerthImplicitWatermarker = perth.DummyWatermarker

    import torch
    torch.set_default_dtype(torch.float32)

    from chatterbox.tts_turbo import ChatterboxTurboTTS
    import torchaudio as ta

    print(f"Loading Chatterbox Turbo on {args.device}...")
    model = ChatterboxTurboTTS.from_pretrained(device=args.device)
    model.t3.float()
    model.s3gen.float()
    model.ve.float()
    print(f"Cloning from {ref}...")
    wav = model.generate(args.text, audio_prompt_path=str(ref))
    ta.save(str(out), wav, model.sr)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
