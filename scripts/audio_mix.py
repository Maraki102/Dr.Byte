"""Final audio mix for every Dr. Byte video: voice on top, music bed auto-ducked under it, SFX on cuts.

    python scripts/audio_mix.py videos/<slug>/final.mp4 --out videos/<slug>/final-mix.mp4 --auto-cuts
    python scripts/audio_mix.py in.mp4 --out out.mp4 --music my_track.mp3 --cuts 3.2 7.9 --pops 1.0 12.4

- Music: `--music` (a track Maria owns or a licence-free one) or, by default, an original ambient bed
  generated here with numpy (no licence questions, different per --seed).
- Ducking: FFmpeg sidechaincompress keyed by the voice; the bed sits about -20 dB and drops a further
  ~10 dB while he speaks, coming back up in pauses.
- SFX: generated "whoosh" on every scene cut (`--cuts`, or `--auto-cuts` = FFmpeg scene detection) and a
  soft "pop" at `--pops` times (text or sticker pop-ins). Kept quiet: they accent, never cover words.
- Loudness: normalised to -14 LUFS, true peak -1.5 dB (YouTube/TikTok/Reels level). Video stream is copied.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import media_duration  # noqa: E402

SR = 44100


def _write_wav(path: Path, data: np.ndarray) -> Path:
    data = np.clip(data, -1, 1)
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((data * 32767).astype("<i2").tobytes())
    return path


def make_whoosh(seconds: float = 0.45, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    noise = rng.standard_normal(n)
    # sweep a simple one-pole low-pass from dark to bright and back
    t = np.linspace(0, 1, n)
    cutoff = 300 + 5000 * np.sin(np.pi * t) ** 2
    alpha = 1 - np.exp(-2 * np.pi * cutoff / SR)
    out = np.empty(n)
    acc = 0.0
    for i in range(n):
        acc += alpha[i] * (noise[i] - acc)
        out[i] = acc
    env = np.sin(np.pi * t) ** 1.5
    out *= env
    pan = np.linspace(-0.6, 0.6, n)  # moves left to right
    stereo = np.stack([out * (1 - pan) / 2, out * (1 + pan) / 2], axis=1)
    return 0.8 * stereo / (np.abs(stereo).max() or 1)


def make_pop(seconds: float = 0.09) -> np.ndarray:
    n = int(SR * seconds)
    t = np.arange(n) / SR
    freq = 950 * np.exp(-t * 18) + 380
    phase = 2 * np.pi * np.cumsum(freq) / SR
    out = np.sin(phase) * np.exp(-t * 45)
    return 0.7 * out / (np.abs(out).max() or 1)


def make_bed(seconds: float, seed: int = 7) -> np.ndarray:
    """Original, calm, slightly mysterious pad loop (minor chords, slow pulse) - no samples, no licence."""
    rng = np.random.default_rng(seed)
    roots = [57, 53, 60, 55]  # A, F, C, G (midi) - shuffled per seed
    rng.shuffle(roots)
    bar = 60 / 72 * 4  # 72 bpm, 4/4
    n = int(SR * seconds)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k, start in enumerate(np.arange(0, seconds, bar)):
        root = roots[k % len(roots)]
        notes = [root, root + 3, root + 7, root + 12] if root in (57, 62) else [root, root + 4, root + 7, root + 12]
        a, b = int(start * SR), min(n, int((start + bar + 0.6) * SR))
        tt = t[a:b] - start
        env = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - bar) * 4)
        chord = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt + rng.uniform(0, 6)) * (0.5 if j else 0.8)
                    for j, m in enumerate(notes))
        out[a:b] += chord * env * 0.25
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * (72 / 60) * t) ** 8  # soft heartbeat-like movement
    sub = np.sin(2 * np.pi * 55 * t) * 0.15 * pulse
    out = out + sub
    fade = np.minimum(1, np.minimum(t / 1.5, (seconds - t) / 2.0))
    out *= np.clip(fade, 0, 1)
    left, right = out, np.roll(out, int(SR * 0.012))  # tiny delay = width
    stereo = np.stack([left, right], axis=1)
    return 0.9 * stereo / (np.abs(stereo).max() or 1)


def detect_cuts(video: Path, threshold: float = 0.3) -> list[float]:
    res = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf",
                          f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"],
                         capture_output=True, text=True)
    return [round(float(x), 2) for x in re.findall(r"pts_time:([0-9.]+)", res.stderr)]


def mix(video: Path, out: Path, music: Path | None, cuts: list[float], pops: list[float], seed: int,
        bed_db: float = -20.0, sfx_db: float = -12.0) -> Path:
    dur = media_duration(video)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        bed = music or _write_wav(tmp / "bed.wav", make_bed(dur + 0.5, seed))
        inputs = ["-i", str(video), "-stream_loop", "-1", "-i", str(bed)]
        sfx = [(c, _write_wav(tmp / f"w{i}.wav", make_whoosh(seed=seed + i))) for i, c in enumerate(cuts)]
        sfx += [(p, _write_wav(tmp / f"p{i}.wav", make_pop())) for i, p in enumerate(pops)]
        for _, f in sfx:
            inputs += ["-i", str(f)]
        # whoosh starts a little before the cut so its peak lands on it
        parts = ["[0:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[voice][key]",
                 f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{dur:.3f},volume={bed_db}dB[bed]",
                 "[bed][key]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=450:makeup=1[ducked]"]
        labels = ["[voice]", "[ducked]"]
        for k, (at, f) in enumerate(sfx, start=2):
            lead = 0.2 if f.name.startswith("w") else 0.0
            ms = max(0, int((at - lead) * 1000))
            parts.append(f"[{k}:a]volume={sfx_db}dB,adelay={ms}|{ms}[s{k}]")
            labels.append(f"[s{k}]")
        parts.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,"
                     "loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", ";".join(parts),
               "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-shortest", str(out)]
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(cmd, check=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", help="video with the voice as its audio track")
    ap.add_argument("--out", required=True)
    ap.add_argument("--music", help="own/licence-free track; default: generated original bed")
    ap.add_argument("--cuts", nargs="*", type=float, default=[], help="scene-cut times (s) for whooshes")
    ap.add_argument("--auto-cuts", action="store_true", help="detect cuts with FFmpeg scene detection")
    ap.add_argument("--pops", nargs="*", type=float, default=[], help="pop-in times (s)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--bed-db", type=float, default=-20.0)
    ap.add_argument("--sfx-db", type=float, default=-12.0)
    args = ap.parse_args()
    video = Path(args.video)
    cuts = sorted(set(args.cuts + (detect_cuts(video) if args.auto_cuts else [])))
    cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 0.8]  # no whoosh spam
    out = mix(video, Path(args.out), Path(args.music) if args.music else None, cuts, args.pops, args.seed,
              args.bed_db, args.sfx_db)
    print(f"mixed: {out}  (whooshes at {cuts}, pops at {args.pops})")


if __name__ == "__main__":
    main()
