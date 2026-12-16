#!/usr/bin/env python3
"""Mobile check: 3 frames of the final MP4 shown at real iPhone size, for a caption legibility check.

  python scripts/phone_check.py videos/<slug>/final-mix.mp4 [--words videos/<slug>/words.json] \
      [--out videos/<slug>/phone-check]

Frames are taken at 3 moments where captions are on screen (from words.json) or at 15/50/85 % of the video.
Each frame is scaled to the width it really has on an iPhone (393 pt wide screen; a 9:16 Short fills it,
a 16:9 video is 393 pt wide in portrait). The sheet `phone-check.png` shows them at 1x (what a viewer sees at
arm's length), with the Shorts UI zones (bottom 20 %, right 15 %) tinted for 9:16 videos.
Look at the sheet (Read tool): every caption word must be readable at 1x; text must not sit in a tinted zone.
Also prints the estimated caption height in points: below MIN_PT is a FAIL (exit 1).
"""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

IPHONE_W_PT = 393          # iPhone 15/16 logical width
MIN_PT = 14                # Apple's smallest comfortable body text is ~11-17 pt; captions need >= 14 pt


def duration(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", path], capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def pick_times(dur: float, words_path: str | None) -> list[float]:
    """Three moments, preferably while a caption word is shown."""
    if words_path and os.path.isfile(words_path):
        words = json.load(open(words_path, encoding="utf-8"))
        words = words.get("words", words) if isinstance(words, dict) else words
        starts = [(float(w["start"]) + float(w["end"])) / 2 for w in words if "start" in w and "end" in w]
        if len(starts) >= 3:
            return [starts[int(len(starts) * f)] for f in (0.15, 0.5, 0.85)]
    return [round(dur * f, 2) for f in (0.15, 0.5, 0.85)]


def grab(path: str, t: float, out: str) -> str:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", out],
                   check=True)
    return out


def caption_height_px(img: Image.Image) -> int:
    """Height of the tallest run of near-white/yellow caption rows in the lower 60 % (rough estimate)."""
    w, h = img.size
    px = img.convert("RGB").load()
    best = run = 0
    for y in range(int(h * 0.4), h):
        bright = sum(1 for x in range(0, w, 4) if min(px[x, y][0], px[x, y][1]) > 215)
        if bright > (w / 4) * 0.04:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


def to_phone(img: Image.Image) -> tuple[Image.Image, float]:
    scale = IPHONE_W_PT / img.size[0]
    return img.resize((IPHONE_W_PT, round(img.size[1] * scale)), Image.LANCZOS), scale


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--words")
    ap.add_argument("--out")
    a = ap.parse_args()
    out_dir = a.out or os.path.join(os.path.dirname(os.path.abspath(a.video)), "phone-check")
    os.makedirs(out_dir, exist_ok=True)

    times = pick_times(duration(a.video), a.words)
    tiles, report, ok = [], [], True
    for i, t in enumerate(times, 1):
        frame = Image.open(grab(a.video, t, os.path.join(out_dir, f"frame-{i}.png")))
        vertical = frame.size[1] > frame.size[0]
        phone, scale = to_phone(frame)
        cap_pt = round(caption_height_px(frame) * scale, 1)
        if vertical:
            d = ImageDraw.Draw(phone, "RGBA")
            pw, ph = phone.size
            d.rectangle([0, int(ph * 0.8), pw, ph], fill=(255, 0, 0, 50))
            d.rectangle([int(pw * 0.85), 0, pw, int(ph * 0.8)], fill=(255, 0, 0, 50))
        status = "OK" if cap_pt >= MIN_PT else ("NO CAPTION FOUND" if cap_pt == 0 else "TOO SMALL")
        if status != "OK":
            ok = False
        report.append(f"frame {i} @ {t:.2f}s: caption ~{cap_pt} pt on iPhone -> {status}")
        tiles.append(phone)

    gap = 16
    sheet = Image.new("RGB", (sum(t.size[0] for t in tiles) + gap * (len(tiles) + 1),
                              max(t.size[1] for t in tiles) + gap * 2), (30, 30, 30))
    x = gap
    for t in tiles:
        sheet.paste(t, (x, gap))
        x += t.size[0] + gap
    sheet_path = os.path.join(out_dir, "phone-check.png")
    sheet.save(sheet_path)
    print("\n".join(report))
    print(f"SHEET {sheet_path}  (look at it at 1x: every caption word must be readable)")
    print("RESULT", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
