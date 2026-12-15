"""High-CTR thumbnail (1280x720): free Pollinations/Flux background + big outlined text.

    python scripts/thumbnail.py --prompt "a glitching robot doctor, dramatic light" \
        --text "HE SWITCHED DEVICES" --out thumbnails/<slug>.jpg

Without network access to image.pollinations.ai (or with --no-ai), a bold gradient background is used.
Pass --image to use your own picture as the background instead.
"""
from __future__ import annotations

import argparse
import io
import textwrap
import urllib.parse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def ai_background(prompt: str, seed: int) -> Image.Image:
    import requests

    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + f"?width={W}&height={H}&model=flux&nologo=true&seed={seed}")
    resp = requests.get(url, timeout=120)
    resp.raise_for_status()
    return Image.open(io.BytesIO(resp.content)).convert("RGB")


def gradient_background() -> Image.Image:
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            t = (x / W + y / H) / 2
            px[x, y] = (int(20 + 200 * t), int(10 + 30 * (1 - t)), int(60 + 120 * (1 - t)))
    return img


def fit(img: Image.Image) -> Image.Image:
    scale = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left, top = (img.width - W) // 2, (img.height - H) // 2
    return img.crop((left, top, left + W, top + H))


def draw_text(img: Image.Image, text: str, color: str) -> Image.Image:
    text = text.upper().strip()
    lines = textwrap.wrap(text, width=14) or [text]
    size = 150 if len(lines) == 1 else 120 if len(lines) == 2 else 96
    font = ImageFont.truetype(FONT, size)
    # darken the left side so text always reads
    shade = Image.new("L", (W, H))
    ImageDraw.Draw(shade).rectangle([0, 0, int(W * 0.62), H], fill=150)
    shade = shade.filter(ImageFilter.GaussianBlur(80))
    img = Image.composite(Image.new("RGB", (W, H)), img, shade)
    d = ImageDraw.Draw(img)
    line_h = int(size * 1.1)
    y = (H - line_h * len(lines)) // 2
    for line in lines:
        d.text((60, y), line, font=font, fill=color, stroke_width=max(6, size // 14), stroke_fill="black")
        y += line_h
    return img


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text", required=True, help="2 to 5 words, the curiosity gap")
    ap.add_argument("--prompt", help="image prompt for the background")
    ap.add_argument("--image", help="use this picture as the background")
    ap.add_argument("--no-ai", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--color", default="#FFE600")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.image:
        bg = Image.open(args.image).convert("RGB")
    elif args.prompt and not args.no_ai:
        try:
            bg = ai_background(args.prompt, args.seed)
        except Exception as exc:  # network blocked or service down: still deliver a thumbnail
            print(f"AI background unavailable ({exc}); using a gradient")
            bg = gradient_background()
    else:
        bg = gradient_background()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    draw_text(fit(bg), args.text, args.color).save(out, quality=92)
    print(f"thumbnail: {out} ({out.stat().st_size // 1024} KB, must stay under 2 MB)")


if __name__ == "__main__":
    main()
