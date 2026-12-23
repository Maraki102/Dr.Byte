"""Free LTX video clips (Lightricks) from Hugging Face Spaces: still image -> moving clip, or text -> clip.

    python scripts/ltx_clip.py --image prompt-vault/.../scene-03.png --prompt "slow push-in, red eye pulses" \
        --seconds 5 --out videos/<slug>/clips/scene-03.mp4 --fit 1080x1920
    python scripts/ltx_clip.py --prompt "neon clinic corridor, camera glides forward" --out clip.mp4

- Image-to-video: Wan 2.2 (14B Lightning, community Space `Saravutw/WAN2.2_I2V_LIGHTNING_4-8step_custom`,
  most realistic, up to ~5 s) first, then `Lightricks/LTX-2-3`, then `Lightricks/ltx-video-distilled`.
  `--engine ltx` or `--engine wan` forces one family.
- Text-to-video: `Lightricks/ltx-video-distilled` (`/text_to_video`).
- Free: Hugging Face ZeroGPU. Anonymous quota from cloud servers is usually used up; a free Hugging Face
  account token gives more. The token is never typed here: set HF_TOKEN, or save it as a network secret for
  the Space hosts (the proxy then injects it - this script sends a placeholder header for it to replace).
- No paid API is ever called. A quota error is reported as such, and the caller falls back to the free code
  animation (HTML frames) for that scene.
- `--fit WxH` scales and crops the clip to the frame (e.g. 1080x1920 for Shorts) with FFmpeg.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

WAN_SPACE = "Saravutw/WAN2.2_I2V_LIGHTNING_4-8step_custom"
SPACES_I2V = [WAN_SPACE, "Lightricks/LTX-2-3", "Lightricks/ltx-video-distilled"]
SPACE_T2V = "Lightricks/ltx-video-distilled"
NEGATIVE = ("worst quality, inconsistent motion, blurry, jittery, distorted, warped face, extra fingers, "
            "text artifacts, watermark, logo")
PLACEHOLDER = "hf_placeholder_replaced_by_proxy"


class QuotaError(RuntimeError):
    pass


def _client(space: str, token: str | None):
    from gradio_client import Client
    return Client(space, token=token, verbose=False) if token else Client(space, verbose=False)


def _video_path(result) -> str:
    """Spaces return a path, a dict {'video': path}, or a tuple whose first item is one of those."""
    if isinstance(result, (list, tuple)):
        result = result[0]
    if isinstance(result, dict):
        result = result.get("video") or result.get("path") or result.get("value")
    if not result or not Path(str(result)).exists():
        raise RuntimeError(f"no video file in the Space result: {result!r}")
    return str(result)


def _call(space: str, token: str | None, image: str | None, prompt: str, seconds: float, w: int, h: int, seed: int):
    from gradio_client import handle_file
    c = _client(space, token)
    if space == WAN_SPACE:
        r = c.predict(input_image=handle_file(image), last_image=None, prompt=prompt, steps=6,
                      negative_prompt=NEGATIVE, duration_seconds=float(min(seconds, 5.0)), guidance_scale=1,
                      guidance_scale_2=1, seed=seed, randomize_seed=False, quality=5,
                      scheduler="UniPCMultistep", flow_shift=3.0, frame_multiplier=16, safe_mode=False,
                      video_component=True, api_name="/generate_video")
    elif space == "Lightricks/LTX-2-3":
        r = c.predict(handle_file(image), prompt, float(seconds), False, seed, False, h, w, api_name="/generate_video")
    elif image:
        r = c.predict(prompt, NEGATIVE, handle_file(image), None, h, w, "image-to-video", float(seconds), 9, seed,
                      False, 1, True, api_name="/image_to_video")
    else:
        r = c.predict(prompt, NEGATIVE, None, None, h, w, "text-to-video", float(seconds), 9, seed, False, 1, True,
                      api_name="/text_to_video")
    return _video_path(r)


def generate(prompt: str, image: str | None, seconds: float, w: int, h: int, seed: int,
             engine: str = "auto") -> tuple[str, str]:
    env_token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    tokens = [env_token] if env_token else [None, PLACEHOLDER]
    spaces = SPACES_I2V if image else [SPACE_T2V]
    if engine == "wan":
        spaces = [WAN_SPACE] if image else []
    elif engine == "ltx":
        spaces = [x for x in spaces if x != WAN_SPACE]
    if not spaces:
        raise RuntimeError("Wan 2.2 needs --image (make the still first with scripts/flux_image.py)")
    errors = []
    for space in spaces:
        for token in tokens:
            try:
                return _call(space, token, image, prompt, seconds, w, h, seed), space
            except Exception as exc:  # quota, auth, busy Space, changed API
                msg = (str(exc).splitlines() or [type(exc).__name__])[0][:300]
                errors.append(f"{space} ({'token' if token else 'anonymous'}): {msg}")
    text = " | ".join(errors)
    if "quota" in text.lower():
        raise QuotaError("ZeroGPU quota used up (free tier). Add a free Hugging Face token or retry later. " + text)
    raise RuntimeError(text)


def fit(src: str, out: Path, size: str) -> None:
    w, h = (int(x) for x in size.lower().split("x"))
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps=30,format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf, "-an", "-c:v", "libx264",
                    "-crf", "18", str(out)], check=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prompt", required=True, help="motion prompt from prompt-vault (camera, action, light)")
    ap.add_argument("--image", help="still to animate (image-to-video); omit for text-to-video")
    ap.add_argument("--seconds", type=float, default=5.0)
    ap.add_argument("--width", type=int, default=576, help="generation size (multiple of 32)")
    ap.add_argument("--height", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--negative", help="negative prompt of the chosen prompt-vault variant (added to the default one)")
    ap.add_argument("--engine", choices=["auto", "wan", "ltx"], default="auto")
    ap.add_argument("--fit", help="final frame size, e.g. 1080x1920")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.negative:
        global NEGATIVE
        NEGATIVE = f"{NEGATIVE}, {args.negative.strip().rstrip(',')}"
    try:
        import gradio_client  # noqa: F401
    except ImportError:
        sys.exit("gradio_client missing: uv pip install --system --exclude-newer 2026-12-01 gradio_client")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        path, space = generate(args.prompt, args.image, args.seconds, args.width, args.height, args.seed,
                               args.engine)
    except QuotaError as exc:
        print(f"QUOTA: {exc}")
        sys.exit(3)
    except Exception as exc:
        print(f"FAILED: {exc}")
        sys.exit(1)
    if args.fit:
        fit(path, out, args.fit)
    else:
        shutil.copy(path, out)
    print(f"clip: {out}  (from {space}, {args.seconds}s)")


if __name__ == "__main__":
    main()
