#!/usr/bin/env python3
"""Assemble the finished film from the files you drop into assets/ (FFmpeg only, no paid service).

    python3 dr-byte-studio/assemble_video.py dr-byte-studio/productions/<folder> [--assets dr-byte-studio/assets] [--out film.mp4]

assets/ naming (the shot number comes from FULL_STORYBOARD.csv, 1-based, 3 digits or more):
    assets/shots/shot_001.mp4   (or shot_001.png/.jpg: shown for the shot's length with a slow zoom)
    assets/voice/voiceover_01.mp3 ... voiceover_06.mp3   (one per act; .wav/.m4a also ok)
    assets/music/bed.mp3        (optional; ducked under the voice, loops)
Output: <folder>/FILM_45MIN.mp4 (1920x1080, 24 fps, burned-in subtitles) + subtitles.srt.
Subtitles are split from voiceover_0X.txt in proportion to each act's real audio length (no Whisper needed).
Missing shots are replaced by a dark card, and the script lists them so you know what is still to generate.
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H, FPS = 1920, 1080, 24
TEMPO = 0.931  # slower, darker documentary pace: voice 41.9 -> ~45 min (pitch kept)


def dur(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def ff(*a: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *a], check=True)


def find(folder: Path, stem: str) -> Path | None:
    for ext in (".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".mp3", ".wav", ".m4a"):
        if (folder / f"{stem}{ext}").exists():
            return folder / f"{stem}{ext}"
    return None


def srt_time(t: float) -> str:
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


def make_srt(prod: Path, voice_lengths: dict[int, float], out: Path) -> None:
    idx, offset, lines = 1, 0.0, []
    for n in sorted(voice_lengths):
        txt = (prod / f"voiceover_{n:02d}.txt").read_text(encoding="utf-8")
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", " ".join(txt.split())) if s.strip()]
        chunks = []
        for s in sentences:  # at most ~9 words per subtitle
            w = s.split()
            chunks += [" ".join(w[i:i + 9]) for i in range(0, len(w), 9)]
        total = sum(len(c) for c in chunks) or 1
        t = offset
        for c in chunks:
            d = voice_lengths[n] * len(c) / total
            lines.append(f"{idx}\n{srt_time(t)} --> {srt_time(t + d)}\n{c}\n")
            idx, t = idx + 1, t + d
        offset += voice_lengths[n]
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("production")
    ap.add_argument("--assets", default=str(HERE / "assets"))
    ap.add_argument("--out")
    args = ap.parse_args()
    prod, assets = Path(args.production).resolve(), Path(args.assets).resolve()
    tmp = prod / "_tmp"
    tmp.mkdir(exist_ok=True)

    voices = {n: find(assets / "voice", f"voiceover_{n:02d}") for n in range(1, 7)}
    voices = {n: p for n, p in voices.items() if p}
    if not voices:
        sys.exit("No voice files in assets/voice/ (voiceover_01.mp3 ...)")
    vlen = {n: dur(p) / TEMPO for n, p in voices.items()}

    # 1. one audio track: acts in order
    listing = tmp / "voices.txt"
    listing.write_text("".join(f"file '{p}'\n" for p in voices.values()), encoding="utf-8")
    voice_all = tmp / "voice_all.wav"
    ff("-f", "concat", "-safe", "0", "-i", str(listing), "-af", f"atempo={TEMPO}", "-ar", "48000", "-ac", "2", str(voice_all))
    total = dur(voice_all)

    # 2. shots, each stretched/cut to its slot in film time (scaled to the real audio length)
    with open(prod / "FULL_STORYBOARD.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    planned_end = max(float(r["end_s"]) for r in rows) or total
    scale = total / planned_end
    parts, missing = [], []
    for i, r in enumerate(rows, 1):
        length = max(0.5, (float(r["end_s"]) - float(r["start_s"])) * scale)
        part = tmp / f"p{i:04d}.mp4"
        src = find(assets / "shots", f"shot_{i:03d}")
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p"
        if src and src.suffix.lower() in (".mp4", ".mov", ".webm"):
            ff("-stream_loop", "-1", "-i", str(src), "-t", f"{length:.3f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(part))
        elif src:
            frames = int(length * FPS)
            zoom = f"zoompan=z='min(zoom+0.0006,1.15)':d={frames}:s={W}x{H}:fps={FPS},format=yuv420p"
            ff("-loop", "1", "-i", str(src), "-t", f"{length:.3f}", "-vf", f"scale=3840:-1,{zoom}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(part))
        else:
            missing.append(i)
            ff("-f", "lavfi", "-i", f"color=c=0x0b1030:s={W}x{H}:r={FPS}", "-t", f"{length:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(part))
        parts.append(part)
        print(f"\rshots {i}/{len(rows)}", end="", flush=True)
    print()
    (tmp / "parts.txt").write_text("".join(f"file '{p}'\n" for p in parts), encoding="utf-8")
    video = tmp / "video.mp4"
    ff("-f", "concat", "-safe", "0", "-i", str(tmp / "parts.txt"), "-c", "copy", str(video))

    # 3. subtitles + audio mix + final
    srt = prod / "subtitles.srt"
    make_srt(prod, vlen, srt)
    out = Path(args.out) if args.out else prod / "FILM_45MIN.mp4"
    music = find(assets / "music", "bed")
    inputs = ["-i", str(video), "-i", str(voice_all)]
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        af = ("[1:a]asplit=2[vo][k];[2:a]volume=-22dB[m];[m][k]sidechaincompress=threshold=0.02:ratio=10:attack=20:release=500[d];"
              "[vo][d]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5[a]")
    else:
        af = "[1:a]loudnorm=I=-16:TP=-1.5[a]"
    style = "FontName=DejaVu Sans,FontSize=22,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Alignment=2,MarginV=60"
    logo = assets / "brand" / "logo.png"  # Dr. Byte logo, bottom right, whole film (replaces on-screen cards)
    n_in = inputs.count("-i")
    inputs += ["-i", str(logo)]
    vf = (f"[0:v]subtitles={srt}:force_style='{style}'[s];[{n_in}:v]scale=240:-1,format=rgba,colorchannelmixer=aa=0.85[lg];"
          f"[s][lg]overlay=W-w-36:H-h-30[v]")
    ff(*inputs, "-filter_complex", f"{vf};{af}", "-map", "[v]", "-map", "[a]",
       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", str(out))
    print(f"film: {out}  ({total / 60:.1f} min)")
    if missing:
        print(f"{len(missing)} shots have no file yet (dark card used): {missing[:20]}{' ...' if len(missing) > 20 else ''}")


if __name__ == "__main__":
    main()
