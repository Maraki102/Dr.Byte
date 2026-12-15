"""Free FLUX.1-schnell stills from the Hugging Face Space (hook frame, thumbnail background).

    python scripts/flux_image.py --prompt "<prompt from prompt-vault>" --size 768x1344 --out videos/<slug>/hook.png
    python scripts/flux_image.py --prompt "..." --size 1344x768 --upscale 1920x1080 --out thumbnails/<slug>-bg.png

- Space `black-forest-labs/FLUX.1-schnell`, endpoint `/infer` (prompt, seed, randomize_seed, width, height, steps).
- Free ZeroGPU quota only (same rules as scripts/ltx_clip.py: HF_TOKEN or a network secret for the Space host).
  Exit code 3 = quota used up -> the caller keeps the HTML/CSS thumbnail or code animation.
- Dr. Byte himself is never generated here (character lock): FLUX is for scenes, objects and places.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

SPACE = "black-forest-labs/FLUX.1-schnell"
PLACEHOLDER = "hf_placeholder_replaced_by_proxy"


def _image_path(result) -> str:
    if isinstance(result, (list, tuple)):
        result = result[0]
    if isinstance(result, dict):
        result = result.get("path") or result.get("image") or result.get("value")
    if not result or not Path(str(result)).exists():
        raise RuntimeError(f"no image file in the Space result: {result!r}")
    return str(result)


def generate(prompt: str, w: int, h: int, seed: int) -> str:
    from gradio_client import Client
    env_token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    errors = []
    for token in ([env_token] if env_token else [None, PLACEHOLDER]):
        try:
            c = Client(SPACE, token=token, verbose=False) if token else Client(SPACE, verbose=False)
            return _image_path(c.predict(prompt, seed, False, w, h, 4, api_name="/infer"))
        except Exception as exc:
            errors.append((str(exc).splitlines() or [type(exc).__name__])[0][:300])
    text = " | ".join(errors)
    if "quota" in text.lower() or "limit" in text.lower():
        print(f"QUOTA: {text}")
        sys.exit(3)
    raise RuntimeError(text)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--size", default="768x1344", help="generation size, multiples of 32 (max ~1440)")
    ap.add_argument("--upscale", help="final size, e.g. 1080x1920 or 1920x1080 (lanczos scale + crop)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    w, h = (int(x) for x in a.size.lower().split("x"))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        path = generate(a.prompt, w, h, a.seed)
    except Exception as exc:
        print(f"FAILED: {exc}")
        sys.exit(1)
    if a.upscale:
        tw, th = (int(x) for x in a.upscale.lower().split("x"))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-vf",
                        f"scale={tw}:{th}:force_original_aspect_ratio=increase:flags=lanczos,crop={tw}:{th}",
                        str(out)], check=True)
    else:
        shutil.copy(path, out)
    print(f"image: {out}")


if __name__ == "__main__":
    main()
