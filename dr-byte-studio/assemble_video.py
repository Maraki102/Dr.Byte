#!/usr/bin/env python3
"""Dr. Byte Studio, cloud edition: assemble the finished video with FFmpeg only (no GPU, 0 EUR, no stock footage).

    python3 dr-byte-studio/assemble_video.py dr-byte-studio/productions/<folder> [--format film|short] [--limit N] [--small]

Inputs (made by generate_media.py, all inside <folder>/media/):
    voice/voiceover_NN.mp3     the voice, one file per act (film) or one file (short)
    images/img_NNN.jpg + manifest.json   AI images; shots share images, every reuse gets another move and a mirror
Plus FULL_STORYBOARD.csv / storyboard.csv and voiceover_*.txt (for subtitles) in <folder>.
Output: <folder>/FILM_45MIN.mp4 (film, 1920x1080) or FINAL_SHORT.mp4 (short, 1080x1920), 24 fps, subtitles burned in,
        optional <name>_small.mp4 (--small, under 500 MB, good for the iPad).

Look (all FFmpeg, no GPU):
  - every shot: smooth zoom-in / zoom-out / pan, subtle camera shake, film grain, vignette, teal-amber grade
  - shots with Dr. Byte: his reference picture (shorts/ref/dr-byte-reference.jpg, character lock) over the AI clinic
    background; audio-reactive pulse/glow: the voice loudness (measured per 1/12 s) drives brightness and saturation
    of his picture and of the room, through FFmpeg sendcmd + eq
  - automatic subtitles from voiceover_*.txt, Dr. Byte logo bottom right (replaces any cards), original ambient music
    bed (generated from code, no licence) ducked under the voice
Missing image: nearest finished image of the same kind; none at all: a dark procedural frame (the log says so).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "scripts"))
FPS = 24
REF = ROOT / "shorts" / "ref" / "dr-byte-reference.jpg"


def run(*a: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *a], check=True)


def dur(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


def mentions_dr_byte(t: str) -> bool:
    t = t.lower()
    return "dr. byte" in t or "dr byte" in t


def srt_time(t: float) -> str:
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}".replace(".", ",")


def make_srt(files: list[Path], lengths: list[float], out: Path) -> None:
    idx, offset, blocks = 1, 0.0, []
    for f, length in zip(files, lengths):
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", " ".join(f.read_text(encoding="utf-8").split())) if s.strip()]
        chunks = []
        for s in sentences:  # at most ~9 words per subtitle line pair
            w = s.split()
            chunks += [" ".join(w[i:i + 9]) for i in range(0, len(w), 9)]
        total = sum(len(c) for c in chunks) or 1
        t = offset
        for c in chunks:
            d = length * len(c) / total
            blocks.append(f"{idx}\n{srt_time(t)} --> {srt_time(t + d)}\n{c}\n")
            idx, t = idx + 1, t + d
        offset += length
    out.write_text("\n".join(blocks), encoding="utf-8")


def voice_envelope(wav: Path, hop: float = 1 / 12):
    """Loudness of the voice per `hop` seconds, 0..1 (smoothed). Drives the audio-reactive pulse."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype="<i2").astype("float32") / 32768
    n = int(8000 * hop)
    k = len(x) // n
    rms = np.sqrt((x[: k * n].reshape(k, n) ** 2).mean(axis=1))
    env = np.clip(rms / (np.percentile(rms, 95) or 1), 0, 1)
    sm = np.convolve(env, np.array([0.25, 0.5, 0.25]), mode="same")
    return sm, hop


# --------------------------------------------------------------------------- shots
def motion(variant: int, frames: int, shake: float):
    """Slow cinematic camera: dolly-in, dolly-out, slow pans. zoompan z / x / y; on = output frame; shake = tiny handheld breath."""
    n = max(frames, 1)
    sx, sy = f"+{shake}*sin(on*0.07)", f"+{shake}*cos(on*0.09)"   # slow breathing drift, no jitter
    centre_x, centre_y = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    moves = [
        (f"1.0+0.10*on/{n}", centre_x, centre_y),                          # slow dolly-in
        (f"1.10-0.10*on/{n}", centre_x, centre_y),                         # slow dolly-out
        ("1.10", f"(iw-iw/zoom)*on/{n}", centre_y),                        # slow pan right
        ("1.10", f"(iw-iw/zoom)*(1-on/{n})", centre_y),                    # slow pan left
        (f"1.0+0.09*on/{n}", "(iw-iw/zoom)*0.3", "(ih-ih/zoom)*0.3"),      # dolly-in drifting up-left
        (f"1.0+0.09*on/{n}", "(iw-iw/zoom)*0.7", "(ih-ih/zoom)*0.7"),      # dolly-in drifting down-right
    ]
    z, x, y = moves[variant % len(moves)]
    return z, x + sx, y + sy


def look(grain: int = 7) -> str:
    """One colour grade for every picture: same camera, same film stock."""
    return ("eq=contrast=1.12:saturation=0.88:brightness=-0.03,"
            "colorbalance=bs=0.06:gs=0.02:rs=-0.03:bh=-0.02:gh=0.01:rh=0.04,"
            "vignette=PI/4,"
            f"noise=alls={grain}:allf=t+u")


def render_shot(job: dict) -> Path:
    W, H, i, length = job["W"], job["H"], job["i"], job["length"]
    frames = max(int(round(length * FPS)), 2)
    out: Path = job["out"]
    if out.exists() and out.stat().st_size > 1000:
        return out
    variant = (i + job["reuse"] * 3) % 6
    z, x, y = motion(variant, frames, 2.0 if job["short"] else 2.5)
    flip = "hflip," if job["reuse"] % 2 else ""
    big_w, big_h = int(W * 1.5), int(H * 1.5)
    bg = (f"scale={big_w}:{big_h}:force_original_aspect_ratio=increase,crop={big_w}:{big_h},{flip}"
          f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={FPS},{look()}")
    common = ["-t", f"{length:.3f}", "-r", str(FPS), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
              "-pix_fmt", "yuv420p", "-threads", "2"]
    if not job["dr_byte"]:
        run("-i", str(job["image"]), "-vf", bg, "-frames:v", str(frames), *common, str(out))
        return out
    # Dr. Byte shot: AI clinic background + his reference picture, audio-reactive pulse via sendcmd + eq
    cmd = out.with_suffix(".cmd")
    env, hop = job["env"]
    t0 = job["start"]
    lines = []
    steps = int(length / hop)
    for k in range(steps):
        idx = min(int((t0 + k * hop) / hop), len(env) - 1)
        e = float(env[idx])
        lines.append(f"{k * hop:.3f} eq@p brightness {0.02 + 0.11 * e:.3f}, eq@p saturation {1.0 + 0.45 * e:.3f}, "
                     f"eq@p contrast {1.0 + 0.10 * e:.3f}, eq@b brightness {0.0 + 0.05 * e:.3f};")
    cmd.write_text("\n".join(lines) or "0 eq@p brightness 0;", encoding="utf-8")
    ch = int(H * (0.50 if job["short"] else 0.52))
    px = ("W*0.5-w/2" if job["short"] else ("W*0.07" if i % 2 else "W-w-W*0.07"))
    py = ("H*0.06+10*sin(t*1.3)" if not job["short"] else "H*0.12+12*sin(t*1.3)")
    fc = (f"[0:v]{bg},sendcmd=f='{cmd}',eq@b=brightness=0:contrast=1[b];"
          f"[1:v]scale=-2:{ch},format=rgba,eq@p=brightness=0.02:saturation=1:contrast=1[c];"
          f"[b][c]overlay=x={px}:y={py}:shortest=1[v]")
    run("-i", str(job["image"]), "-loop", "1", "-framerate", str(FPS), "-i", str(REF), "-filter_complex", fc,
        "-map", "[v]", "-frames:v", str(frames), *common, str(out))
    cmd.unlink(missing_ok=True)
    return out


def placeholder_image(path: Path, w: int, h: int, seed: int) -> None:
    from generate_media import placeholder
    placeholder(path, w, h, seed)


def ensure_logo(path: Path) -> Path:
    if path.exists():
        return path
    from PIL import Image, ImageDraw, ImageFont
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (360, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((2, 2, 357, 107), 18, fill=(8, 14, 32, 200), outline=(60, 160, 255, 255), width=3)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)
    except OSError:
        f = ImageFont.load_default()
    d.text((26, 28), "Dr. Byte", font=f, fill=(255, 255, 255, 255))
    d.ellipse((290, 40, 326, 76), fill=(255, 30, 30, 255))
    d.ellipse((298, 48, 318, 68), fill=(255, 150, 150, 255))
    im.save(path)
    return path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("production")
    ap.add_argument("--format", choices=["film", "short"], default="film")
    ap.add_argument("--media", help="default: <production>/media")
    ap.add_argument("--tempo", type=float, help="voice speed; film default 0.931 (about 45 min), short 1.0")
    ap.add_argument("--limit", type=int, default=0, help="render only the first N shots (quick test)")
    ap.add_argument("--small", action="store_true", help="also write a <500 MB copy")
    ap.add_argument("--no-music", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--out")
    a = ap.parse_args()
    short = a.format == "short"
    W, H = (1080, 1920) if short else (1920, 1080)
    tempo = a.tempo or (1.0 if short else 0.931)
    prod = Path(a.production).resolve()
    media = Path(a.media).resolve() if a.media else prod / "media"
    tmp = prod / "_tmp"
    tmp.mkdir(exist_ok=True)

    voices = sorted((media / "voice").glob("voiceover_[0-9]*.mp3"))
    if not voices:
        sys.exit(f"no voice files in {media / 'voice'} - run generate_media.py first")
    txts = sorted(prod.glob("voiceover_[0-9]*.txt")) or [prod / "voiceover.txt"]
    vlen = [dur(p) / tempo for p in voices]
    lst = tmp / "voices.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in voices), encoding="utf-8")
    voice_all = tmp / "voice_all.wav"
    run("-f", "concat", "-safe", "0", "-i", str(lst), "-af", f"atempo={tempo}", "-ar", "48000", "-ac", "2", str(voice_all))
    total_audio = dur(voice_all)
    print(f"voice: {total_audio / 60:.1f} min", flush=True)

    sb = prod / "FULL_STORYBOARD.csv"
    sb = sb if sb.exists() else prod / "storyboard.csv"
    rows = list(csv.DictReader(open(sb, encoding="utf-8")))
    planned_end = max(float(r["end_s"]) for r in rows) or total_audio
    scale = total_audio / planned_end
    manifest = json.loads((media / "images" / "manifest.json").read_text(encoding="utf-8"))
    images, plan = manifest["images"], manifest["shots"]
    idir = media / "images"
    clinic_ids = [im["id"] for im in images if im["kind"] == "clinic"]
    scene_ids = [im["id"] for im in images if im["kind"] == "scene"]

    def image_for(shot: int) -> tuple[Path, int]:
        p = plan.get(str(shot), {"image": scene_ids[0] if scene_ids else 0, "dr_byte": False, "reuse": 0})
        pool = clinic_ids if p["dr_byte"] else scene_ids
        want = p["image"]
        have = [k for k in pool if (idir / f"img_{k:03d}.jpg").exists()]
        if have:
            use = min(have, key=lambda k: abs(k - want))
            return idir / f"img_{use:03d}.jpg", p["reuse"] + (0 if use == want else 1)
        fallback = idir / f"placeholder_{want:03d}.jpg"
        if not fallback.exists():
            placeholder_image(fallback, W, H, want)
            print(f"  WARNING: no AI image for shot {shot}; using a dark placeholder", flush=True)
        return fallback, p["reuse"]

    env = voice_envelope(voice_all)
    sel = rows[: a.limit] if a.limit else rows
    jobs, t = [], 0.0
    for i, r in enumerate(sel, 1):
        length = max(0.5, (float(r["end_s"]) - float(r["start_s"])) * scale)
        img, reuse = image_for(i)
        jobs.append({"i": i, "W": W, "H": H, "short": short, "length": length, "start": t, "image": img, "reuse": reuse,
                     "dr_byte": bool(plan.get(str(i), {}).get("dr_byte")) and REF.exists(), "env": env,
                     "out": tmp / f"s{i:04d}.mp4"})
        t += length
    done = 0
    parts = []
    with ThreadPoolExecutor(max_workers=max(1, a.jobs)) as pool:
        for p in pool.map(render_shot, jobs):
            parts.append(p)
            done += 1
            if done % 10 == 0 or done == len(jobs):
                print(f"shots {done}/{len(jobs)}", flush=True)
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
    video = tmp / "video.mp4"
    run("-f", "concat", "-safe", "0", "-i", str(tmp / "parts.txt"), "-c", "copy", str(video))
    film_len = min(total_audio, t) if a.limit else total_audio

    # subtitles, logo, music, final mix
    srt = prod / "subtitles.srt"
    make_srt(txts, vlen, srt)
    logo = ensure_logo(HERE / "assets" / "brand" / "logo.png")
    inputs = ["-i", str(video), "-i", str(voice_all), "-i", str(logo)]
    af = "[1:a]loudnorm=I=-16:TP=-1.5[a]"
    if not a.no_music:
        try:
            import audio_mix
            bed = tmp / "bed.wav"
            audio_mix._write_wav(bed, audio_mix.make_bed(film_len + 5, seed=11))
            inputs += ["-i", str(bed)]
            af = ("[1:a]asplit=2[vo][k];[3:a]volume=-22dB[m];[m][k]sidechaincompress=threshold=0.02:ratio=10:attack=20:release=500[d];"
                  "[vo][d]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5[a]")
        except Exception as exc:
            print(f"music bed skipped: {exc}", flush=True)
    # locked Viral Template: Shorts captions are white bold with a black shadow, centred at Y = 68 % (libass PlayResY 288: baseline 84 up)
    size = "FontSize=13,MarginV=84" if short else "FontSize=22,MarginV=60"
    style = (f"FontName=DejaVu Sans,{size},Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=1,Shadow=2,Alignment=2"
             if short else f"FontName=DejaVu Sans,{size},Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Alignment=2")
    lw = 200 if short else 240
    vf = (f"[0:v]subtitles={srt}:force_style='{style}'[s];[2:v]scale={lw}:-1,format=rgba,colorchannelmixer=aa=0.85[lg];"
          f"[s][lg]overlay=W-w-36:H-h-30[v]")
    out = Path(a.out) if a.out else prod / ("FINAL_SHORT.mp4" if short else "FILM_45MIN.mp4")
    run(*inputs, "-filter_complex", f"{vf};{af}", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "22", "-maxrate", "4000k", "-bufsize", "8000k", "-c:a", "aac", "-b:a", "160k", "-t", f"{film_len:.2f}", str(out))
    print(f"video: {out}  ({film_len / 60:.1f} min, {out.stat().st_size / 1e6:.0f} MB)", flush=True)
    if a.small:
        small = out.with_name(out.stem + "_small.mp4")
        run("-i", str(out), "-c:v", "libx264", "-preset", "veryfast", "-b:v", "1100k", "-maxrate", "1500k", "-bufsize", "3000k",
            "-c:a", "aac", "-b:a", "128k", str(small))
        print(f"small copy: {small} ({small.stat().st_size / 1e6:.0f} MB)", flush=True)


if __name__ == "__main__":
    main()
