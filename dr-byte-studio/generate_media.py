#!/usr/bin/env python3
"""Dr. Byte Studio, cloud edition: voice + images, 0 EUR, runs on any Linux box (GitHub Actions / Codespaces).

    python3 dr-byte-studio/generate_media.py dr-byte-studio/productions/<folder> [--format film|short] [--only voice|images]
        [--voice en-US-AndrewMultilingualNeural] [--max-images 150] [--time-budget-min 330] [--offline]

Reads from the production folder: FULL_STORYBOARD.csv (or storyboard.csv) and voiceover_*.txt (or voiceover.txt).
Writes to <folder>/media/:  voice/voiceover_NN.mp3   images/img_NNN.jpg   images/manifest.json

1. VOICE  - edge-tts (free). Long acts are cut into ~250-word chunks with retries (one long call gets cut off), then joined.
2. IMAGES - Pollinations.ai free endpoint, 100% AI, no stock footage:
     https://image.pollinations.ai/prompt/<prompt>?width=..&height=..&nologo=true
   Film = 1920x1080, Short = 1080x1920. The anonymous free tier allows ONE image per ~45 s per network, so the script
   sleeps exactly as long as the API says ("Retry after Ns"). A 45-minute film has ~384 shots: that would be ~5 h, so
   shots share images (--max-images, default 150, spread evenly; the assembler gives each reuse a different move/mirror).
   If you own a free Pollinations key, set POLLINATIONS_API_KEY (GitHub secret); it is sent as a Bearer token.
   Out of time or the API keeps failing: shots reuse the nearest finished image; never a stop.
   Shots with Dr. Byte keep the character lock: his picture comes from shorts/ref/dr-byte-reference.jpg (assembler);
   the AI only paints the empty Clinic-of-Bytes background for them.
Resumable: existing files are skipped (GitHub Actions cache keeps media/ between runs).
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_VOICE = "en-US-AndrewMultilingualNeural"
UA = "dr-byte-studio/1.0 (open-source video pipeline)"
STYLE = ("dark cinematic documentary still, shallow depth of field, high contrast, motivated dramatic lighting, "
         "desaturated teal and amber grade, no text, no letters, no logos, no readable numbers, no faces of real people")
CLINIC_BACKGROUNDS = [
    "empty dark basement laboratory with a glowing blue blueprint grid on the walls, humming server racks, "
    "a flickering neon sign, a leather patient couch, cold cyan light from the left",
    "empty dark clinic corner, a wall of cracked phones like a trophy cabinet, blue blueprint grid, one hard key light from above",
    "empty basement lab, analog oscilloscopes and CRT monitors glowing green and cyan, cables on the floor, deep shadows",
    "empty dark laboratory, a whiteboard with chalk diagrams, a desk lamp as the only warm light, servers humming in the dark",
    "empty dark clinic reception, red neon glow on the wall, a prescription printer on the desk, blue haze",
    "empty underground lab corridor, blueprint grid walls, soft volumetric haze, a single flickering tube light",
]


def sh(*cmd: str) -> None:
    subprocess.run(cmd, check=True)


def mentions_dr_byte(text: str) -> bool:
    t = text.lower()
    return "dr. byte" in t or "dr byte" in t


def find_storyboard(folder: Path) -> Path:
    for n in ("FULL_STORYBOARD.csv", "storyboard.csv"):
        if (folder / n).exists():
            return folder / n
    sys.exit(f"no FULL_STORYBOARD.csv / storyboard.csv in {folder}")


def voice_files(folder: Path) -> list[Path]:
    files = sorted(folder.glob("voiceover_[0-9]*.txt")) or ([folder / "voiceover.txt"] if (folder / "voiceover.txt").exists() else [])
    if not files:
        sys.exit(f"no voiceover_*.txt in {folder}")
    return files


# ------------------------------------------------------------------ voice
async def _tts(text: str, voice: str, out: Path) -> None:
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    await edge_tts.Communicate(text, voice, rate="+0%", proxy=proxy).save(str(out))


def synth_chunk(text: str, voice: str, out: Path) -> None:
    for attempt in range(1, 7):
        try:
            asyncio.run(_tts(text, voice, out))
            if out.exists() and out.stat().st_size > 2000:
                return
        except Exception as exc:  # truncated audio, network blips
            print(f"    tts retry {attempt}: {str(exc)[:90]}", flush=True)
        time.sleep(4 * attempt)
    sys.exit(f"edge-tts failed for a chunk ({voice})")


def make_voice(folder: Path, media: Path, voice: str) -> None:
    vdir = media / "voice"
    vdir.mkdir(parents=True, exist_ok=True)
    for src in voice_files(folder):
        m = re.search(r"(\d+)", src.stem)
        n = int(m.group(1)) if m else 1
        out = vdir / f"voiceover_{n:02d}.mp3"
        if out.exists():
            continue
        paras = [p for p in src.read_text(encoding="utf-8").split("\n") if p.strip()]
        chunks, cur, words = [], [], 0
        for p in paras:
            cur.append(p)
            words += len(p.split())
            if words >= 250:
                chunks.append("\n".join(cur))
                cur, words = [], 0
        if cur:
            chunks.append("\n".join(cur))
        parts = []
        for i, c in enumerate(chunks):
            part = vdir / f"_{n:02d}_{i:02d}.mp3"
            synth_chunk(c, voice, part)
            parts.append(part)
            print(f"  voice {src.name}: chunk {i + 1}/{len(chunks)}", flush=True)
        lst = vdir / f"_{n:02d}.list"
        lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
        sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out))
        for p in parts + [lst]:
            p.unlink(missing_ok=True)
        print(f"  voice done: {out.name}", flush=True)


# ------------------------------------------------------------------ images
def plan_images(rows: list[dict], max_images: int) -> dict:
    """Which image every shot uses. Dr. Byte shots share a few clinic backgrounds; other shots share evenly."""
    plan: dict[str, dict] = {}
    drs = [i for i, r in enumerate(rows, 1) if mentions_dr_byte(r.get("image_prompt", ""))]
    others = [i for i, r in enumerate(rows, 1) if i not in set(drs)]
    n_bg = min(len(CLINIC_BACKGROUNDS), max(1, len(drs))) if drs else 0
    budget = max(1, max_images - n_bg)
    unique = min(budget, len(others))
    images: list[dict] = []
    for b in range(n_bg):
        images.append({"id": len(images), "kind": "clinic", "prompt": CLINIC_BACKGROUNDS[b]})
    base = len(images)
    for k in range(unique):
        first = others[int(k * len(others) / unique)]  # shot whose prompt paints this image
        images.append({"id": len(images), "kind": "scene", "prompt": rows[first - 1]["image_prompt"]})
    for pos, i in enumerate(drs):
        plan[str(i)] = {"image": pos % max(n_bg, 1), "dr_byte": True, "reuse": pos // max(n_bg, 1)}
    seen: dict[int, int] = {}
    for pos, i in enumerate(others):
        idx = base + int(pos * unique / len(others))
        plan[str(i)] = {"image": idx, "dr_byte": False, "reuse": seen.get(idx, 0)}
        seen[idx] = seen.get(idx, 0) + 1
    return {"images": images, "shots": plan}


def pollinations(prompt: str, w: int, h: int, seed: int, dest: Path, key: str | None) -> bool:
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt[:1500])}"
           f"?width={w}&height={h}&nologo=true&model=flux&seed={seed}")
    headers = {"User-Agent": UA}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    for attempt in range(1, 9):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=180) as r:
                data = r.read()
                if r.headers.get_content_type().startswith("image") and len(data) > 5000:
                    dest.write_bytes(data)
                    return True
                raise RuntimeError("not an image")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:300]
            m = re.search(r"[Rr]etry after (\d+)s", body)
            wait = int(m.group(1)) + 2 if m else min(20 * attempt, 120)
            print(f"    HTTP {e.code} (attempt {attempt}); waiting {wait}s", flush=True)
            if e.code in (401, 403):
                print(f"    {body[:160]}")
            time.sleep(wait)
        except Exception as exc:
            print(f"    error {str(exc)[:80]} (attempt {attempt})", flush=True)
            time.sleep(min(15 * attempt, 90))
    return False


def placeholder(dest: Path, w: int, h: int, seed: int) -> None:
    """Procedural dark frame so the pipeline can be tested offline (clearly not a final image)."""
    import numpy as np
    from PIL import Image
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = rng.uniform(0.2, 0.8) * w, rng.uniform(0.2, 0.8) * h
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(w, h)
    base = np.clip(1 - d * 1.6, 0, 1) ** 2
    tint = rng.choice([[0.2, 0.55, 0.8], [0.8, 0.45, 0.2], [0.3, 0.7, 0.6]])
    img = (base[..., None] * np.array(tint) * 170 + rng.normal(0, 4, (h, w, 1)) + 8).clip(0, 255).astype("uint8")
    Image.fromarray(img).save(dest, quality=88)


def make_images(folder: Path, media: Path, fmt: str, max_images: int, budget_min: float, offline: bool, delay: float) -> None:
    rows = list(csv.DictReader(open(find_storyboard(folder), encoding="utf-8")))
    w, h = (1080, 1920) if fmt == "short" else (1920, 1080)
    idir = media / "images"
    idir.mkdir(parents=True, exist_ok=True)
    plan = plan_images(rows, max_images)
    plan["size"] = [w, h]
    (idir / "manifest.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    imgs = plan["images"]
    order = sorted(imgs, key=lambda im: (im["kind"] != "clinic", (im["id"] * 0.6180339887) % 1))  # spread: clinic first, then even coverage
    key = os.environ.get("POLLINATIONS_API_KEY") or None
    t0, made, failed = time.time(), 0, 0
    todo = [im for im in order if not (idir / f"img_{im['id']:03d}.jpg").exists()]
    print(f"images: {len(imgs)} planned for {len(rows)} shots, {len(todo)} still to make ({'offline placeholders' if offline else 'Pollinations'})", flush=True)
    for im in todo:
        dest = idir / f"img_{im['id']:03d}.jpg"
        if offline:
            placeholder(dest, w, h, im["id"])
            continue
        if (time.time() - t0) / 60 > budget_min:
            print(f"  time budget ({budget_min} min) used: remaining shots reuse the nearest finished image", flush=True)
            break
        prompt = f"{im['prompt']}. {STYLE}"
        ok = pollinations(prompt, w, h, 1000 + im["id"], dest, key)
        if ok:
            made += 1
            if made % 10 == 0:
                print(f"  images {made}/{len(todo)}  elapsed {(time.time() - t0) / 60:.0f} min", flush=True)
            time.sleep(delay)
        else:
            failed += 1
            print(f"  image {im['id']} failed after retries; shot will reuse a neighbour", flush=True)
            if failed >= 6 and made == 0:
                print("  Pollinations refuses every request from this network (see the HTTP lines above). "
                      "Set POLLINATIONS_API_KEY or run again later; assembling with placeholders instead.", flush=True)
                break
    have = sum(1 for im in imgs if (idir / f"img_{im['id']:03d}.jpg").exists())
    print(f"images done: {have}/{len(imgs)} exist ({made} new, {failed} failed)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("production")
    ap.add_argument("--format", choices=["film", "short"], default="film")
    ap.add_argument("--only", choices=["voice", "images"])
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--max-images", type=int, default=150)
    ap.add_argument("--time-budget-min", type=float, default=330.0, help="stop making images after this many minutes")
    ap.add_argument("--delay", type=float, default=1.0, help="extra seconds between images (the API's own wait is honoured)")
    ap.add_argument("--offline", action="store_true", help="placeholder frames instead of AI images (tests only)")
    a = ap.parse_args()
    folder = Path(a.production).resolve()
    media = folder / "media"
    media.mkdir(exist_ok=True)
    if a.only != "images":
        make_voice(folder, media, a.voice)
    if a.only != "voice":
        make_images(folder, media, a.format, a.max_images, a.time_budget_min, a.offline, a.delay)


if __name__ == "__main__":
    main()
