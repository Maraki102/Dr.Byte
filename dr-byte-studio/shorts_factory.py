#!/usr/bin/env python3
"""Fast Shorts Factory: viral_brief.json -> 5 finished 9:16 Shorts (0 EUR, FFmpeg only, no GPU, no stock footage).

    python3 dr-byte-studio/shorts_factory.py [--brief viral_brief.json] [--out dr-byte-studio/output] [--only 1,2]
        [--images-per-short 12] [--image-budget-min 200] [--workers 8] [--offline]

Per Short (24-28 s, 1080x1920, 30 fps):
  voice   edge-tts en-US-AndrewMultilingualNeural, rate +6%, WordBoundary timings -> exact captions and cuts
  images  12 AI images (Pollinations.ai, 1080x1920) downloaded IN PARALLEL (ThreadPoolExecutor) for all Shorts together
  shots   one shot per script beat (about 1.8-2.2 s). Shot 1 (0-2 s) is ALWAYS shocking visual proof, never Dr. Byte's face.
          Dr. Byte (white coat, red eye, robotic hand - from shorts/ref/dr-byte-reference.jpg, character lock) enters from shot 2
          with a pulsing red glow behind him
  edit    FFmpeg -preset veryfast: alternating zoom-in/out + pans, camera shake (stronger on the hook), film grain,
          2-3 word captions in the centre (spoken word in yellow), whoosh on cuts, pop on Dr. Byte entries, music bed, -14 LUFS
Writes  <out>/short_01.mp4 .. short_05.mp4, short_NN.json (title, description, tags, checks) and manifest.json.

Pollinations' anonymous tier allows ONE image per ~45 s per network, so 60 images take about 45 minutes without a key
(the script honours the API's "retry after"). With a free key (env POLLINATIONS_API_KEY) it is a few minutes.
A Short is marked status "needs_review" (and the uploader skips it) when it fails a quality gate:
fewer than 9 of its 12 images are real AI images, duration outside 22-30 s, a shot longer than 4 s, or no real voice timings.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
from assemble_video import dur, ensure_logo, look, motion  # noqa: E402
from cine_sfx import ensure_sfx  # noqa: E402
import dr_alive  # noqa: E402
import gfx_scenes  # noqa: E402  (own graphics: chat screens, bars, ratings)
import viral_template as vt  # noqa: E402  (the locked Viral Template, Maria 25.12.2026)

W, H, FPS = 1080, 1920, 30
VOICE, RATE = "en-US-AndrewMultilingualNeural", "+6%"
REF = ROOT / "shorts" / "ref" / "dr-byte-reference.jpg"
DR_W = 400  # Dr. Byte is small and perfectly still (Maria, 25.12.2026: no moving mouth), parked in the top-right corner
DR_PAD = int(DR_W * 0.08)  # margin around the animated Dr. Byte clip (sparks, lean)  # Dr. Byte's width on the 1080 px frame
UA = "dr-byte-studio/1.0 (open-source video pipeline)"
CINE = vt.CINE_TEMPLATE.replace(" --ar 9:16", "")  # fixed cinema template on EVERY shot; the API takes the 9:16 size separately
GUARD = ("no text, no letters, no logos, no readable numbers, no people, no human figures, no mannequins, no faces, "
         "no hands, no watermark")
# lens rotation for the 12 shots (shot 1 = macro hook; 2, 6, 9, 12 carry Dr. Byte, so those frames are empty scenes for him to stand in)
SHOTS = [
    "sharp extreme close-up of one instantly recognisable object filling the frame, razor-sharp focus on it, high contrast, never blurry or abstract",
    "low-angle shot of a dark laboratory, empty centre of the frame, light from a monitor bank behind",
    "over-the-shoulder POV looking at a glowing screen, the screen is the only light",
    "wide atmospheric establishing shot, small object in a huge dark space, fog layers",
    "medium close-up of one object on a table, hard side light from a window slit",
    "dutch-angle shot of a server room, empty centre, red and teal practical lights",
    "high-angle top-down shot, one bright object on a dark surface",
    "slow tracking POV down a dim corridor, a single light at the end",
    "close dark laboratory background with a hard rim light from the left, empty centre",
    "extreme close-up of a glowing screen edge, reflections in the glass",
    "wide silhouette shot against a bright rectangle of light, deep shadows",
    "medium shot in the dark laboratory, empty centre, a cold teal key light from the left",
]
DR_SHOTS = vt.DR_BEATS    # 1-based shots where Dr. Byte stands (first at 3.0 s, alternating with proof shots): their scene stays empty for him
TWIST_SHOT = vt.TWIST_BEAT  # biggest reveal: sub drop (the hook gets one too)
CUTOUT = ROOT / "shorts" / "ref" / "dr-byte-cutout.png"

GLOW_ID = "glow.png"
DR_ID = "dr_cine.png"


def ffmpeg(*a: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *a], check=True)


# ------------------------------------------------------------------ voice
async def _tts(text: str, voice_path: Path, rate: str = None):
    import edge_tts
    c = edge_tts.Communicate(text, VOICE, rate=rate or RATE, boundary="WordBoundary",
                             proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy"))
    audio, words = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append({"t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7, "w": ch["text"]})
    voice_path.write_bytes(bytes(audio))
    return words


def make_voice(text: str, out: Path, rate: str = None) -> list[dict]:
    for attempt in range(1, 9):
        try:
            words = asyncio.run(_tts(text, out, rate))
            if words and out.stat().st_size > 4000:
                return words
        except Exception as exc:
            print(f"    voice retry {attempt}: {str(exc)[:70]}", flush=True)
        time.sleep(2 + attempt)
    raise RuntimeError("edge-tts failed")


def trim_voice(path: Path, words: list[dict]) -> list[dict]:
    """edge-tts starts with a little silence: cut it so the first word is heard on frame 0, and shift the word timings."""
    lead = max(words[0]["t"] - 0.03, 0.0)
    if lead < 0.02:
        return words
    tmp = path.with_name("voice_trim.mp3")
    ffmpeg("-i", str(path), "-af", f"atrim=start={lead:.3f},asetpts=PTS-STARTPTS", "-c:a", "libmp3lame", "-q:a", "2", str(tmp))
    tmp.replace(path)
    return [{**w, "t": max(w["t"] - lead, 0.0)} for w in words]


def beat_times(beats: list[dict], words: list[dict]) -> list[float]:
    """Start time of every beat = start of its first spoken word."""
    counts = [len(b["line"].split()) for b in beats]
    if len(words) == sum(counts):
        starts, i = [], 0
        for c in counts:
            starts.append(words[i]["t"])
            i += c
        starts[0] = 0.0
        return starts
    total = words[-1]["t"] + words[-1]["d"]  # fallback: proportional to word count
    acc, starts = 0, []
    for c in counts:
        starts.append(total * acc / sum(counts))
        acc += c
    return starts


# ------------------------------------------------------------------ images (parallel, shared rate gate)
class Gate:
    """One shared clock so parallel workers respect Pollinations' 'retry after' together."""
    def __init__(self, spacing: float):
        self.lock, self.next_ok, self.spacing = threading.Lock(), 0.0, spacing

    def wait(self) -> None:
        while True:
            with self.lock:
                d = self.next_ok - time.time()
                if d <= 0:
                    self.next_ok = time.time() + self.spacing  # reserve a slot
                    return
            time.sleep(min(d, 5))

    def penalty(self, seconds: float) -> None:
        with self.lock:
            self.next_ok = max(self.next_ok, time.time() + seconds)


def fetch_image(prompt: str, seed: int, dest: Path, gate: Gate, key: str | None, deadline: float) -> bool:
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt[:1400])}"
           f"?width={W}&height={H}&nologo=true&model=flux&seed={seed}")
    headers = {"User-Agent": UA}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    while time.time() < deadline:
        gate.wait()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=150) as r:
                data = r.read()
                if r.headers.get_content_type().startswith("image") and len(data) > 5000:
                    dest.write_bytes(data)
                    return True
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:300]
            m = re.search(r"[Rr]etry after (\d+)s", body)
            gate.penalty(int(m.group(1)) + 2 if m else 30)
            if e.code in (401, 403):
                print(f"    Pollinations {e.code}: {body[:120]}", flush=True)
        except Exception:
            gate.penalty(15)
    return False


def placeholder(dest: Path, seed: int) -> None:
    from generate_media import placeholder as ph
    ph(dest, W, H, seed)


def shot_prompt(k: int, visual: str) -> str:
    """Lens for shot k (0-based) + the beat's own subject + the cinema code, same camera on every frame."""
    extra = ", empty scene, no people, no characters" if (k + 1) in DR_SHOTS else ""
    return f"{SHOTS[k % len(SHOTS)]}. Subject: {visual.strip()}{extra}. {CINE}. {GUARD}"


def make_dr_cine(dest: Path) -> Path:
    """Dr. Byte (character lock, background removed) with real face shadows: dark on the left, teal-amber grade,
    red eye kept glowing, bottom edge faded so he rises out of the dark. Pure PIL/numpy, no model needed."""
    if dest.exists():
        return dest
    import numpy as np
    from PIL import Image, ImageFilter
    im = Image.open(CUTOUT).convert("RGBA")
    scale = DR_W / im.width
    im = im.resize((DR_W, int(im.height * scale)), Image.LANCZOS)
    a = np.array(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    h, w = al.shape
    yy, xx = np.mgrid[0:h, 0:w]
    # key light from the right: left third falls into shadow, lower part darker
    shade = 0.46 + 0.54 * np.clip((xx / w) * 1.35 - 0.05, 0, 1) ** 0.9
    shade *= 1.0 - 0.28 * np.clip((yy / h - 0.55) / 0.45, 0, 1)
    out = rgb * shade[..., None]
    # teal in the shadows, amber in the highlights (same palette as the film grade)
    lum = out.mean(-1, keepdims=True) / 255.0
    out = out * (1 + 0.10 * (lum - 0.5)) + np.array([-6, 4, 10]) * (1 - lum) + np.array([10, 4, -8]) * lum
    # keep the red cybernetic eye alive: pull the original pixels back where it is strongly red
    red = (rgb[..., 0] > 190) & (rgb[..., 1] < 110) & (rgb[..., 2] < 110)
    redm = np.array(Image.fromarray((red * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255.0
    out = out * (1 - redm[..., None]) + rgb * 1.08 * redm[..., None]
    # fade the lower edge (the source is cropped there) and soften the very top
    fade = np.clip((h - yy) / (h * 0.16), 0, 1)
    al = al * fade
    img = np.dstack([out.clip(0, 255), al.clip(0, 255)]).astype("uint8")
    Image.fromarray(img, "RGBA").save(dest)
    return dest


# ------------------------------------------------------------------ captions (ASS)
def ass_time(t: float) -> str:
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def make_ass(words: list[dict], total: float, out: Path, hook_text: str = "", hook_end: float = 0.0, card: bool = False) -> None:
    """Clean white DejaVu Sans Bold cards of 2-3 words, Outline 1 + Shadow 2, low but above the Shorts UI
    (bottom edge 330 px from the bottom), centred under Dr. Byte, never over his face."""
    hook_text = hook_text.replace("—", "").replace("–", "").strip()
    words = [dict(w, w=w["w"].replace("—", "").replace("–", "")) for w in words]
    if hook_text and hook_end > 0.3:
        words = [w for w in words if w["t"] >= hook_end - 0.02]   # the hook line is shown once, big, instead of small cards
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or (len(cur) == 2 and sum(len(x["w"]) for x in cur) > 12):
            chunks.append(cur)
            cur = []
    if cur:
        if chunks and len(cur) == 1:
            chunks[-1].append(cur[0])
        else:
            chunks.append(cur)
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,"
            "ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
            "Style: Cap,DejaVu Sans,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC0000000,-1,0,0,0,100,100,0,0,1,3,4,2,90,90,330,1\n"
            "Style: Hook,Anton,190,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB0000000,0,0,0,0,100,100,2,0,1,9,5,5,70,70,0,1\n\n"
            "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")
    if card:   # Anton, mid-lower third, thick black outline (like the headline cards)
        head = head.replace("Style: Cap,DejaVu Sans,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HC0000000,-1,0,0,0,100,100,0,0,1,3,4,2,90,90,330,1",
                            "Style: Cap,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,9,4,2,50,50,770,1")
    lines = []
    if hook_text and hook_end > 0.3 and not card:   # big hook title over the very first frame, in sync with the first spoken line
        lines.append(f"Dialogue: 1,{ass_time(0.0)},{ass_time(hook_end)},Hook,,0,0,0,,{{\\an5\\pos(540,620)\\fad(0,150)}}{hook_text.upper().replace(' ', chr(92) + 'N', 0)}")
    for n, ck in enumerate(chunks):
        start = ck[0]["t"]
        end = chunks[n + 1][0]["t"] if n + 1 < len(chunks) else min(ck[-1]["t"] + ck[-1]["d"] + 0.15, total)
        for i, x in enumerate(ck):   # the spoken word turns yellow and pops a little, the rest stays white
            ws = x["t"]
            we = ck[i + 1]["t"] if i + 1 < len(ck) else max(end, ws + 0.1)
            text = " ".join((f"{{\\c&H00E5FF&\\fscx110\\fscy110}}{y['w'].upper()}{{\\c&HFFFFFF&\\fscx100\\fscy100}}" if (vt.CAPTION_HILITE and j == i)
                             else y["w"].upper()) for j, y in enumerate(ck))
            fade = f"{{\\an5\\pos(540,{int(H * vt.CAPTION_Y)})}}" + ("{\\fad(60,0)}" if i == 0 else "")   # Y = 68 % of the frame: Shorts safe zone
            lines.append(f"Dialogue: 0,{ass_time(ws)},{ass_time(max(we, ws + 0.08))},Cap,,0,0,0,,{fade}{text}")
    out.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ video
def ensure_shade(path: Path) -> Path:
    """Black gradient over the lower 40 % of the frame: captions stay readable on bright shots, like a film's lower-third darkening."""
    if path.exists():
        return path
    import numpy as np
    from PIL import Image
    yy = np.arange(H)[:, None].repeat(W, 1).astype("float32")
    a = (np.clip((yy - H * 0.60) / (H * 0.40), 0, 1) ** 1.3 * 0.72 * 255).astype("uint8")
    img = np.zeros((H, W, 4), dtype="uint8")
    img[..., 3] = a
    Image.fromarray(img, "RGBA").save(path)
    return path


def ensure_glow(path: Path) -> Path:
    if path.exists():
        return path
    import numpy as np
    from PIL import Image
    gw, gh = 270, 480
    yy, xx = np.mgrid[0:gh, 0:gw]
    d = np.sqrt(((xx - gw / 2) / (gw * 0.95)) ** 2 + ((yy - gh * 0.27) / (gh * 0.38)) ** 2)
    a = (np.clip(1 - d, 0, 1) ** 1.6 * 235).astype("uint8")
    img = np.zeros((gh, gw, 4), dtype="uint8")
    img[..., 0], img[..., 1], img[..., 2], img[..., 3] = 255, 20, 20, a
    Image.fromarray(img, "RGBA").save(path)
    return path


PEOPLE_TAGS = re.compile(r"\b(woman|women|man|men|girl|boy|child|children|kid|person|people|portrait|face|faces|eyes?|selfie|couple|"
                         r"family|baby|model|lady|guy|human|crowd|doctor|nurse|patient|student|worker|christmas|xmas)\b", re.I)


def stock_shot(job: dict) -> Path | None:
    """Real stock footage (Pixabay 4K, free licence) for one beat, cut to the shot length. Tries every query as a video first,
    then as a photo with a slow push-in; only clips whose tags contain the query's key noun and no people are used."""
    out: Path = job["out"]
    if out.exists() and out.stat().st_size > 1000:
        return out
    import broll
    queries = [q for q in job["queries"] if q.strip()]
    for kind, search in (("video", broll.search_pixabay), ("photo", broll.search_pixabay_photos)):
        for q in queries:
            noun = re.findall(r"[a-z]+", q.lower())[-1]
            try:
                cands = [x for x in search(q)
                         if not PEOPLE_TAGS.search(str(x.get("tags", ""))) and re.search(rf"\b{noun}", str(x.get("tags", "")).lower())]
                c = broll.pick(cands, job["length"], job["used"], q, min_rel=0.5)
            except Exception as exc:
                print(f"  stock search failed ({q}): {exc}", flush=True)
                continue
            if not c:
                continue
            ext = Path(c["url"].split("?")[0]).suffix or (".jpg" if kind == "photo" else ".mp4")
            job["used"].add(c["id"])
            try:
                raw = broll.download(c["url"], job["cache"] / f"{c['id']}{ext}")
                if kind == "photo":
                    broll.photo_clip(raw, out, job["length"], W, H)
                else:
                    broll.cut(raw, out, job["length"], W, H, offset=0.5 if c["duration"] and c["duration"] > job["length"] + 1 else 0.0)
            except Exception as exc:   # one bad clip must never sink the whole Short: try the next candidate
                print(f"  stock clip failed ({q}): {str(exc)[:90]}", flush=True)
                out.unlink(missing_ok=True)
                continue
            job["credit"] = f"{kind}: {c['page']} ({c['author']}) q='{q}'"
            return out
    return None


def flow_parts(folder: Path, d: Path, starts: list, ends: list, total: float, beats: list | None = None, n: int = 1, cards: bool = False) -> list:
    """Own clips (Google Flow etc.): normalise each to 1080x1920 / 30 fps, join them in file-name order into one reel, then give every
    beat the part of the reel at the same relative position (so the footage follows the script), with a punch-in at each cut."""
    clips = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".mp4", ".mov", ".webm", ".m4v"))
    if not clips:
        raise SystemExit(f"no video clips in {folder}")
    norm = []
    for i, c in enumerate(clips):
        o = d / f"flow_{i:02d}.mp4"
        ffmpeg("-i", str(c), "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p",
               "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(o))
        norm.append(o)
    (d / "reel.txt").write_text("".join(f"file '{p}'\n" for p in norm), encoding="utf-8")
    reel = d / "reel.mp4"
    ffmpeg("-f", "concat", "-safe", "0", "-i", str(d / "reel.txt"), "-c", "copy", str(reel))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(reel)],
                               capture_output=True, text=True).stdout.strip())
    print(f"  flow reel: {len(clips)} clips, {dur:.1f}s for a {total:.1f}s Short", flush=True)
    parts = []
    for k in range(len(starts)):
        ln = max(0.5, ends[k] - starts[k])
        off = min(starts[k] * dur / total, max(0.0, dur - ln))
        cut = d / f"flowcut_{k:02d}.mp4"
        ffmpeg("-stream_loop", "-1", "-ss", f"{off:.3f}", "-i", str(reel), "-t", f"{ln:.3f}", "-an", "-r", str(FPS),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(cut))
        p = punch(cut, d / f"shot_{k:02d}.mp4")
        if cards and beats and (k + 1) in TWIST_BEATS:   # mixed style: the diagnosis beats become red headline cards between the cinematic shots
            b = beats[k]
            png = make_card(d / f"card_{k:02d}.png", b.get("tag") or "DR BYTE", b.get("head") or b["line"].upper(), k, n)
            p = card_clip(png, d / f"shot_{k:02d}.mp4", ln)
        elif k == 0:   # the opening frame must read instantly: brighter and punchier
            b = d / "shot_00_b.mp4"
            ffmpeg("-i", str(p), "-vf", "eq=brightness=0.10:contrast=1.2:gamma=1.25:saturation=1.1", "-an", "-c:v", "libx264",
                   "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(b))
            b.replace(p)
        parts.append(p)
    return parts


def punch(src: Path, dst: Path) -> Path:
    """A quick punch-in at every cut (zoom 108 % -> 100 % in 0.22 s): the picture hits the viewer on every new beat."""
    ffmpeg("-i", str(src), "-vf",
           f"scale=w='trunc({W}*(1+0.08*max(0,1-t/0.22))/2)*2':h='trunc({H}*(1+0.08*max(0,1-t/0.22))/2)*2':eval=frame,crop={W}:{H}",
           "-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(dst))
    return dst


# ------------------------------------------------------------------ card style (Anton, yellow headline on a navy card)
ANTON = ROOT / "my-video" / "public" / "fonts" / "Anton-Regular.ttf"
PALETTES = [((12, 30, 122), (3, 6, 40)), ((46, 14, 108), (8, 3, 32)), ((6, 74, 104), (2, 12, 36)), ((104, 14, 46), (28, 3, 14))]
TWIST_BEATS = vt.TWIST_BEATS   # 1-based beats that turn the story: they get the red palette


def make_card(dest: Path, tag: str, head: str, k: int, n: int) -> Path:
    """1080x1920 card: radial navy gradient, yellow sticker with the topic word (top left, slightly tilted), big yellow Anton headline."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    inner, outer = PALETTES[3] if (k + 1) in TWIST_BEATS else PALETTES[(k + n) % 3]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.5) / (W * 0.75)) ** 2 + ((yy - H * 0.40) / (H * 0.55)) ** 2).clip(0, 1)[..., None]
    arr = np.array(inner, np.float32) * (1 - r) + np.array(outer, np.float32) * r
    arr += np.random.default_rng(k + 31 * n).normal(0, 2.2, arr.shape)
    im = Image.fromarray(arr.clip(0, 255).astype("uint8"), "RGB").convert("RGBA")
    lines = [x.strip() for x in head.split("|") if x.strip()][:3] or [head]
    size = 230
    while size > 90:
        f = ImageFont.truetype(str(ANTON), size)
        if max(f.getlength(x) for x in lines) <= 940:
            break
        size -= 6
    f = ImageFont.truetype(str(ANTON), size)
    lh = int(size * 1.12)
    y0 = 650 - lh * len(lines) // 2
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d1, d2 = ImageDraw.Draw(sh), ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        x = (W - f.getlength(ln)) / 2
        d1.text((x + 8, y0 + i * lh + 10), ln, font=f, fill=(0, 0, 0, 170))
        d2.text((x, y0 + i * lh), ln, font=f, fill=(255, 230, 0, 255))
    from PIL import ImageFilter
    im = Image.alpha_composite(Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5))), Image.new("RGBA", im.size, (0, 0, 0, 0)))
    d2 = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d2.text(((W - f.getlength(ln)) / 2, y0 + i * lh), ln, font=f, fill=(255, 230, 0, 255))
    # topic sticker
    tf = ImageFont.truetype(str(ANTON), 104)
    tw = int(tf.getlength(tag)) + 56
    st = Image.new("RGBA", (tw, 150), (0, 0, 0, 0))
    ds = ImageDraw.Draw(st)
    ds.rectangle((0, 0, tw - 1, 149), fill=(255, 230, 0, 255))
    ds.text((28, 6), tag, font=tf, fill=(10, 10, 10, 255))
    st = st.rotate(3, expand=True, resample=Image.BICUBIC)
    shd = Image.new("RGBA", st.size, (0, 0, 0, 0))
    shd.paste((0, 0, 0, 160), mask=st.split()[3])
    im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(8)), (46, 196))
    im.alpha_composite(st, (36, 180))
    im.convert("RGB").save(dest, quality=95)
    return dest


def card_clip(png: Path, out: Path, length: float) -> Path:
    """Static card -> clip with a hard punch-in at the cut (108 % -> 100 % in 0.22 s) and a slow push for the rest."""
    ffmpeg("-framerate", str(FPS), "-loop", "1", "-t", f"{length:.3f}", "-i", str(png), "-vf",
           f"scale=w='trunc({W}*(1+0.08*max(0,1-t/0.22)+0.04*t/{length:.3f})/2)*2':h='trunc({H}*(1+0.08*max(0,1-t/0.22)+0.04*t/{length:.3f})/2)*2':eval=frame,"
           f"crop={W}:{H},fps={FPS},format=yuv420p", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(out))
    return out


def render_shot(job: dict) -> Path:
    """One scene shot: slow dolly / pan on the picture only (Dr. Byte, grade and captions come later, once, on the whole film)."""
    out: Path = job["out"]
    if out.exists() and out.stat().st_size > 1000:
        return out
    frames = max(int(round(job["length"] * FPS)), 2)
    z, x, y = motion(job["variant"], frames, 3.0 if job["hook"] else 2.6)   # slow dolly / pan, never an abrupt zoom
    flip = "hflip," if job["variant"] % 2 else ""
    bw, bh = int(W * 1.3), int(H * 1.3)
    bg = (f"scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},{flip}"
          f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS}")
    enc = ["-t", f"{job['length']:.3f}", "-r", str(FPS), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
           "-pix_fmt", "yuv420p", "-threads", "2"]
    if job["hook"]:  # the opening frame must read instantly: brighter and punchier than the rest
        bg += ",eq=brightness=0.08:contrast=1.18:gamma=1.2:saturation=1.1"
    ffmpeg("-i", str(job["image"]), "-vf", bg, "-frames:v", str(frames), *enc, str(out))
    return out


def compose_film(parts_txt: Path, voice: Path, dr: Path | None, glow: Path, shade: Path, ass: Path,
                 enter_t: float, total: float, raw: Path, card: bool = False, dr_xy: tuple | None = None,
                 dr_windows: list | None = None) -> None:
    """Concat of the scene shots + a small STILL Dr. Byte in the top-right corner (fades in ONCE at enter_t, never moves)
    + dark lower third + the cinema grade + captions, in one encode."""
    e = f"{enter_t:.2f}"
    ease = f"pow(clip(1-(t-{e})/0.55,0,1),2)"            # 1 -> 0 over 0.55 s, eased
    glow_a = f"alpha(X,Y)*(0.30+0.45*abs(sin(2*PI*1.15*T)))*clip((T-{e})/0.6,0,1)"
    ins = ["-f", "concat", "-safe", "0", "-i", str(parts_txt), "-i", str(voice),
           "-framerate", str(FPS), "-loop", "1", "-i", str(glow), "-framerate", str(FPS), "-loop", "1", "-i", str(shade)]
    # Dr. Byte alternates with the proof shots: visible only inside his beats (first one at 3.0 s)
    en = (":enable='" + "+".join(f"between(t,{s0:.2f},{s1:.2f})" for s0, s1 in dr_windows) + "'") if dr_windows else ""
    parts = ["[0:v]format=yuv420p[b]"]
    last = "b"
    if dr is not None:
        ins += ["-framerate", str(FPS), "-loop", "1", "-i", str(dr)]            # input 4: the still, graded cut-out
        parts += [f"[4:v]format=rgba,scale={vt.DR_SCREEN_W}:-1,fade=t=in:st={e}:d=0.35:alpha=1[c]",
                  f"[{last}][c]overlay=x=W-w-{vt.DR_MARGIN_X}:y=H-h-{vt.DR_MARGIN_Y}:shortest=1{en}[o2]"]
        last = "o2"
    if card:
        parts += [f"[{last}]eq=contrast=1.04:saturation=1.06,vignette=PI/5,noise=alls=4:allf=t+u,ass={ass}:fontsdir={ANTON.parent}[v]"]
    else:
        parts += [f"[{last}][3:v]overlay=0:0,{look(7)},ass={ass}:fontsdir={ANTON.parent}[v]"]
    ffmpeg(*ins, "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "1:a", "-af", "aresample=48000,apad",
           "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(raw))


def mix_cine(raw: Path, final: Path, total: float, cuts: list[float], twist_t: float | None) -> None:
    """Sound design (all synthesised, 0 EUR): dark drone at -22 dB ducked under the voice, sub drop on the hook and on the
    plot twist, soft whoosh on the other cuts, then -14 LUFS."""
    sfx = ensure_sfx()
    whoosh_at = [t for t in cuts if twist_t is None or abs(t - twist_t) > 0.15]
    n = len(whoosh_at)
    drops = [0.0] + ([twist_t] if twist_t else [])
    f = ["[0:a]aresample=48000,asplit=2[v][vs]",
         f"[1:a]aresample=48000,volume=-28dB,atrim=0:{total:.2f}[dr]",
         "[dr][vs]sidechaincompress=threshold=0.04:ratio=7:attack=15:release=450[dd]"]
    mix = ["[v]", "[dd]"]
    f.append(f"[2:a]aresample=48000,volume=-13dB,asplit={len(drops)}" + "".join(f"[s{i}]" for i in range(len(drops))))
    for i, t in enumerate(drops):
        f.append(f"[s{i}]adelay={int(t * 1000)}|{int(t * 1000)}[sd{i}]")
        mix.append(f"[sd{i}]")
    if n:
        f.append(f"[3:a]aresample=48000,volume=-20dB,asplit={n}" + "".join(f"[w{i}]" for i in range(n)))
        for i, t in enumerate(whoosh_at):
            f.append(f"[w{i}]adelay={int(max(t - 0.12, 0) * 1000)}|{int(max(t - 0.12, 0) * 1000)}[wd{i}]")
            mix.append(f"[wd{i}]")
    graph = ";".join(f)
    chain = "".join(mix) + f"amix=inputs={len(mix)}:normalize=0:dropout_transition=0,alimiter=limit=0.55:attack=5:release=60:level=false,"
    base = ["-i", str(raw), "-stream_loop", "-1", "-i", str(sfx["dark_drone"]), "-i", str(sfx["sub_drop"]),
            "-i", str(sfx["soft_whoosh"])]
    # two-pass loudness: measure, then apply exactly -14 LUFS with a true-peak limit
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *base, "-filter_complex",
                        f"{graph};{chain}loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json[a]",
                        "-map", "[a]", "-t", f"{total:.2f}", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    ln = "loudnorm=I=-14:TP=-2.0:LRA=11"
    if m:
        d = json.loads(m.group(0))
        ln += (f":measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}"
               f":measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")
    ffmpeg(*base, "-filter_complex", f"{graph};{chain}{ln},alimiter=limit=0.80:attack=2:release=40:level=false,atrim=0:{total:.2f}[a]", "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", str(final))


def concept_meta(c: dict) -> dict:
    beats = c["beats"]
    toks = [t for t in re.split(r"-", c["slug"]) if len(t) >= 5][:2]
    hashtags = ["#Shorts", "#DrByte"] + [f"#{t}" for t in toks] + ["#scamawareness"]
    desc = (f"{beats[0]['line'].strip()} {beats[-1]['line'].strip()}\n\n"
            f"Dr. Byte diagnoses how scams, phones and online habits really work - deadpan, in under 30 seconds.\n\n"
            f"Some scenes are AI-generated.\n\n{' '.join(hashtags[:5])}")
    tags = ["shorts", "dr byte", "scam awareness", "online safety"] + [t for t in c["slug"].split("-") if len(t) >= 4]
    return {"title": c["title"][:100], "description": desc, "tags": list(dict.fromkeys(tags))[:12]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brief", default=str(HERE / "viral_brief.json"))
    ap.add_argument("--out", default=str(HERE / "output"))
    ap.add_argument("--only", help="comma list of Short numbers, e.g. 1,3")
    ap.add_argument("--images-per-short", type=int, default=12)
    ap.add_argument("--image-budget-min", type=float, default=200.0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--stock", action="store_true", help="real Pixabay footage per beat (beat field \"query\") instead of AI images")
    ap.add_argument("--cards", action="store_true", help="typographic card style: Anton headline cards (beat fields tag + head), Dr. Byte only at the end")
    ap.add_argument("--flow", help="folder with own video clips (e.g. made in Google Flow, any number, any order by file name): they are joined into one reel and cut to the beats in script order")
    ap.add_argument("--offline", action="store_true", help="placeholder frames instead of AI images (tests only, never uploaded)")
    a = ap.parse_args()
    t_start = time.time()
    brief = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    concepts = brief["concepts"][:5]
    pick = {int(x) for x in a.only.split(",")} if a.only else set(range(1, len(concepts) + 1))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    work = out / "_work"
    work.mkdir(exist_ok=True)
    logo = ensure_logo(HERE / "assets" / "brand" / "logo.png")  # noqa: F841 (kept for parity with the film pipeline)
    glow = ensure_glow(work / GLOW_ID)
    shade = ensure_shade(work / "shade.png")
    dr_png = make_dr_cine(work / DR_ID) if CUTOUT.exists() else None
    items = [(n, c) for n, c in enumerate(concepts, 1) if n in pick]

    # 1) voices (parallel)
    def do_voice(nc):
        n, c = nc
        d = work / f"{n:02d}"
        d.mkdir(exist_ok=True)
        text = " ".join(b["line"].strip() for b in c["beats"])
        counts = [len(b["line"].split()) for b in c["beats"]]
        for rate in (RATE, "+12%", "+18%", "+24%"):   # speak faster until every beat fits 1.8-4.0 s and the Short <= 29 s
            words = make_voice(text, d / "voice.mp3", rate)
            words = trim_voice(d / "voice.mp3", words)
            if len(words) != sum(counts):
                break
            st, i = [], 0
            for k in counts:
                st.append(words[i]["t"]); i += k
            st.append(words[-1]["t"] + words[-1]["d"] + 0.35)
            if max(b - a for a, b in zip(st, st[1:])) <= 4.0 and st[-1] <= 29.0:
                break
            print(f"    short {n}: too slow at {rate}, speaking faster", flush=True)
        return n, words
    with ThreadPoolExecutor(max_workers=3) as pool:
        voices = dict(pool.map(do_voice, items))
    print(f"voices done in {time.time() - t_start:.0f}s", flush=True)

    # 2) images (parallel, one shared rate gate)
    key = os.environ.get("POLLINATIONS_API_KEY") or None
    gate = Gate(0.0 if key else 46.0)
    deadline = time.time() + a.image_budget_min * 60
    jobs = []
    for n, c in items:
        for k, b in enumerate(c["beats"][: a.images_per_short] if not (a.stock or a.cards or a.flow) else []):
            jobs.append((n, k, shot_prompt(k, b["visual"]), work / f"{n:02d}" / f"img_{k:02d}.jpg"))
    real = {n: 0 for n, _ in items}

    def do_image(j):
        n, k, prompt, dest = j
        if dest.exists() and dest.stat().st_size > 5000:
            return n, True
        if a.offline:
            placeholder(dest, n * 100 + k)
            return n, False
        return n, fetch_image(prompt, 1000 * n + k, dest, gate, key, deadline)
    print(f"images: {len(jobs)} to fetch ({'key' if key else 'anonymous: ~1 per 46 s'}), {a.workers} parallel workers", flush=True)
    done = 0
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        for n, ok in pool.map(do_image, jobs):
            real[n] += int(ok)
            done += 1
            if done % 6 == 0:
                print(f"  images {done}/{len(jobs)}  ({(time.time() - t_start) / 60:.0f} min)", flush=True)

    # 3) shots, captions, final edit
    sys.path.insert(0, str(ROOT / "scripts"))
    manifest = {"date": datetime.now(timezone.utc).isoformat(timespec="seconds"), "shorts": []}
    for n, c in items:
        d = work / f"{n:02d}"
        words = voices[n]
        voice = d / "voice.mp3"
        vlen = dur(voice)
        total = vlen + 0.35
        beats = c["beats"]
        starts = beat_times(beats, words)
        ends = starts[1:] + [total]
        imgs = []
        for k in range(len(beats)):
            p = d / f"img_{k:02d}.jpg"
            imgs.append(p if p.exists() and p.stat().st_size > 5000 else None)
        have = [i for i, p in enumerate(imgs) if p]
        problems = []
        if not have:
            for k in range(len(beats)):
                placeholder(d / f"img_{k:02d}.jpg", n * 100 + k)
                imgs[k] = d / f"img_{k:02d}.jpg"
            have = list(range(len(beats)))
        shots = []
        for k, b in enumerate(beats):
            src = imgs[k] or imgs[min(have, key=lambda h: abs(h - k))]
            shots.append({"image": src, "length": max(0.5, ends[k] - starts[k]), "variant": (k + n) % 6,
                          "dr_byte": (k + 1) in DR_SHOTS and dr_png is not None, "hook": k == 0,
                          "out": d / f"shot_{k:02d}.mp4", "glow": glow, "dr": dr_png, "shade": shade})
        if a.flow:
            parts = flow_parts(Path(a.flow), d, starts, ends, total, beats, n, a.cards)
        elif a.cards and not a.stock:
            parts = []
            for k, b in enumerate(beats):
                if b.get("gfx"):   # own graphics for this beat (chat screen, bars, ratings) instead of a headline card
                    png = gfx_scenes.render(b["gfx"], d / f"gfx_{k:02d}.png", k, n, red=(k + 1) in TWIST_BEATS)
                else:
                    png = make_card(d / f"card_{k:02d}.png", b.get("tag") or "DR BYTE", b.get("head") or b["line"].upper(), k, n)
                parts.append(card_clip(png, d / f"shot_{k:02d}.mp4", shots[k]["length"]))
        elif a.stock:
            used, cache = set(), work / "stock"
            cache.mkdir(exist_ok=True)
            parts = []
            for k, b in enumerate(beats):
                if b.get("gfx"):   # own graphics beat: no stock footage needed
                    png = gfx_scenes.render(b["gfx"], d / f"gfx_{k:02d}.png", k, n, red=(k + 1) in TWIST_BEATS)
                    parts.append(card_clip(png, d / f"shot_{k:02d}.mp4", shots[k]["length"]))
                    continue
                if a.cards and (k + 1) in TWIST_BEATS:   # mixed style: red headline card on every twist beat, real footage between
                    png = make_card(d / f"card_{k:02d}.png", b.get("tag") or "DR BYTE", b.get("head") or b["line"].upper(), k, n)
                    parts.append(card_clip(png, d / f"shot_{k:02d}.mp4", shots[k]["length"]))
                    continue
                sh = {"out": d / f"shot_{k:02d}.mp4", "length": shots[k]["length"], "queries": b.get("queries") or ([b["query"]] if b.get("query") else ["dark technology", "city night"]),
                      "used": used, "cache": cache}
                p = None
                if k == 0 and sh["length"] > 1.8 and len(sh["queries"]) >= 2:
                    # the hook is TWO fast shots (the first 3 seconds must already move twice)
                    half = min(vt.HOOK_SHOT_S, sh["length"] - 0.8)
                    parts2 = []
                    for q2, ln, tag in ((sh["queries"][:1] + sh["queries"][2:], half, "a"), (sh["queries"][1:2] + sh["queries"][2:], sh["length"] - half, "b")):
                        pp = stock_shot({"out": d / f"shot_00{tag}.mp4", "length": ln, "queries": q2, "used": used, "cache": cache})
                        if pp is not None:
                            parts2.append(pp)
                    p = None
                    if len(parts2) == 2:
                        (d / "hook.txt").write_text("".join(f"file '{x}'\n" for x in parts2), encoding="utf-8")
                        ffmpeg("-f", "concat", "-safe", "0", "-i", str(d / "hook.txt"), "-c", "copy", str(sh["out"]))
                        p = sh["out"]
                if p is None:
                    p = stock_shot(sh)
                if p is not None and not (d / f"shot_{k:02d}.punched").exists():
                    tmp = punch(p, d / f"shot_{k:02d}_p.mp4")
                    tmp.replace(p)
                    (d / f"shot_{k:02d}.punched").write_text("1")
                if p is not None:
                    print(f"  beat {k + 1}: {sh.get('credit', '')[:110]}", flush=True)
                if p is None:   # no usable stock clip (no match, no key, download failed): a headline card keeps the Short whole
                    print(f"  short {n} beat {k + 1}: no stock match for {sh['queries']} - headline card instead", flush=True)
                    png = make_card(d / f"card_{k:02d}.png", b.get("tag") or "DR BYTE", b.get("head") or b["line"].upper(), k, n)
                    p = card_clip(png, d / f"shot_{k:02d}.mp4", shots[k]["length"])
                parts.append(p)
        else:
            with ThreadPoolExecutor(max_workers=os.cpu_count() or 2) as pool:
                parts = list(pool.map(render_shot, shots))
        (d / "parts.txt").write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
        raw = d / "raw.mp4"
        if a.cards:
            make_ass(words, total, d / "cap.ass", card=True)
            enter_t = starts[1] if len(starts) > 1 else 3.0
            dr_win = None                             # Dr. Byte stays in the bottom-right corner from 3.0 s to the end
            from PIL import Image as _I
            drh = _I.open(dr_png).height if dr_png else 0
            compose_film(d / "parts.txt", voice, dr_png, glow, shade, d / "cap.ass", enter_t, total, raw, card=True,
                         dr_xy=(W - DR_W - 30, 60), dr_windows=dr_win)
        else:
            make_ass(words, total, d / "cap.ass", beats[0]["line"].strip(), starts[1] if len(starts) > 1 else 0.0)
            enter_t = starts[1] if len(starts) > 1 else 3.0
            dr_win = None
            compose_film(d / "parts.txt", voice, dr_png, glow, shade, d / "cap.ass", enter_t, total, raw, dr_windows=dr_win)
        final = out / f"short_{n:02d}.mp4"
        cuts = starts[1:]
        twist_t = starts[TWIST_SHOT - 1] if len(starts) >= TWIST_SHOT else None
        mix_cine(raw, final, total, cuts, twist_t)
        length = dur(final)
        n_real = real[n] if not (a.stock or a.cards or a.flow) else len(beats)  # stock mode: every shot is a real clip or reuse, checked above
        if not a.offline and n_real < 9:
            problems.append(f"only {n_real}/{len(beats)} real AI images (needs 9)")
        if a.offline:
            problems.append("offline test run (placeholder images)")
        if not 22 <= length <= 30:
            problems.append(f"duration {length:.1f}s outside 22-30 s")
        if max(s["length"] for s in shots) > 4.0:
            problems.append("a shot is longer than 4 s")
        if len(words) < 40:
            problems.append("too few voice timings")
        problems += [f"template: {e}" for e in vt.check_concept(c)]   # locked Viral Template: any breach keeps the Short out of the upload
        off = [f"{k + 1}:{ends[k] - starts[k]:.1f}s" for k in range(len(beats)) if not (1.2 if k == 0 else 1.8) <= ends[k] - starts[k] <= 4.2]
        if off:
            problems.append(f"3-second blocks off ({', '.join(off)})")
        meta = concept_meta(c)
        meta.update({"file": final.name, "slug": c["slug"], "duration": round(length, 1), "real_images": n_real,
                     "status": "ok" if not problems else "needs_review", "problems": problems})
        (out / f"short_{n:02d}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
        manifest["shorts"].append(meta)
        print(f"short {n}: {final.name} {length:.1f}s {meta['status']} {problems or ''}", flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"all done in {(time.time() - t_start) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
