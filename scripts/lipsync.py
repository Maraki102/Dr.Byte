"""Dr. Byte talks: lip sync his lines onto the living idle clip, free (LatentSync on Hugging Face ZeroGPU).

    python scripts/lipsync.py --audio videos/<slug>/voice.mp3 --start 9.3 --end 15.6 --out videos/<slug>/clips/drbyte-talk-1.mp4

- Picture: `shorts/ref/dr-byte-idle.mp4` (Dr. Byte breathing, blinking, eye glowing; made once with Wan 2.2,
  reused every day so it costs no GPU). It is looped to the line's length.
- Lip sync: Space `fffiloni/LatentSync` (`/generate_lip_sync_video`: video + audio). It needs about 180 s of the
  free daily ZeroGPU quota per call, so the autopilot joins all of Dr. Byte's lines of a Short into ONE call
  where possible (use --start/--end for one stretch of the voice).
- Token: HF_TOKEN (environment variable) or a network secret for the Space host.
- Exit 3 = quota used up: the caller uses the idle clip without lip sync (he still moves; the line plays as
  voiceover) and notes it in the log. No paid service is ever called.
- Output: 1080x1920, 30 fps, no audio (the voice is mixed later).
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDLE = ROOT / "shorts" / "ref" / "dr-byte-idle.mp4"
SPACE = "fffiloni/LatentSync"
PLACEHOLDER = "hf_placeholder_replaced_by_proxy"


def _run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def prepare(audio: str, start: float | None, end: float | None, tmp: Path, idle: Path) -> tuple[Path, Path, float]:
    """Cut the voice stretch (16 kHz mono wav) and loop the idle clip (ping-pong, 25 fps, 540x960) to its length."""
    wav = tmp / "line.wav"
    cut = (["-ss", f"{start}"] if start is not None else []) + (["-to", f"{end}"] if end is not None else [])
    _run(["ffmpeg", "-y", "-loglevel", "error", *cut, "-i", audio, "-ar", "16000", "-ac", "1", str(wav)])
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(wav)], capture_output=True, text=True, check=True).stdout.strip())
    pingpong = tmp / "pingpong.mp4"
    _run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(idle), "-filter_complex",
          "[0:v]scale=540:960,fps=25,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[v]", "-map", "[v]", "-an",
          str(pingpong)])
    video = tmp / "idle-long.mp4"
    _run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(pingpong), "-t", f"{dur:.3f}",
          "-an", "-c:v", "libx264", "-crf", "18", str(video)])
    return video, wav, dur


def _video_path(r) -> str:
    if isinstance(r, (list, tuple)):
        r = r[0]
    if isinstance(r, dict):
        r = r.get("video") or r.get("path") or r.get("value")
    if not r or not Path(str(r)).exists():
        raise RuntimeError(f"no video in the Space result: {r!r}")
    return str(r)


def lipsync(video: Path, wav: Path) -> str:
    from gradio_client import Client, handle_file
    env_token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")
    errors = []
    for token in ([env_token] if env_token else [None, PLACEHOLDER]):
        try:
            c = Client(SPACE, token=token, verbose=False) if token else Client(SPACE, verbose=False)
            return _video_path(c.predict(handle_file(str(video)), handle_file(str(wav)),
                                         api_name="/generate_lip_sync_video"))
        except Exception as exc:
            errors.append((str(exc).splitlines() or [type(exc).__name__])[0][:300])
    text = " | ".join(errors)
    if "quota" in text.lower():
        print(f"QUOTA: {text}")
        sys.exit(3)
    raise RuntimeError(text)


def finish(src: str, out: Path, seconds: float) -> None:
    _run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-t", f"{seconds:.3f}", "-vf",
          "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,format=yuv420p",
          "-an", "-c:v", "libx264", "-crf", "18", str(out)])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--audio", required=True, help="the Short's voice.mp3")
    ap.add_argument("--start", type=float, help="start of Dr. Byte's line in the voice (s)")
    ap.add_argument("--end", type=float, help="end of the line (s)")
    ap.add_argument("--idle", default=str(IDLE))
    ap.add_argument("--no-sync", action="store_true", help="only loop the idle clip (no GPU)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        video, wav, dur = prepare(a.audio, a.start, a.end, Path(t), Path(a.idle))
        if a.no_sync:
            finish(str(video), out, dur)
            print(f"idle (no lip sync): {out}")
            return
        try:
            synced = lipsync(video, wav)
        except Exception as exc:
            print(f"FAILED: {exc}")
            sys.exit(1)
        finish(synced, out, dur)
    print(f"lip-synced: {out} ({dur:.1f}s)")


if __name__ == "__main__":
    main()
