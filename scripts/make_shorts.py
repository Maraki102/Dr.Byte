"""Cut vertical 9:16 Shorts (1080x1920) with dynamic word-by-word captions from a main video.

    python scripts/make_shorts.py videos/<slug>/final.mp4 --words videos/<slug>/words.json \
        --segments 12-40 61.5-95 120-150 --out shorts/<slug>/

A wide video is centred over a blurred, zoomed copy of itself; a vertical one is scaled to fill.
Captions sit above the bottom 20% so the YouTube buttons never cover them.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import ass_captions, ffmpeg_filter_path, load_words, run, words_in_range  # noqa: E402

W, H = 1080, 1920


def parse_segment(text: str) -> tuple[float, float]:
    start, end = (float(x) for x in text.split("-"))
    if end <= start:
        raise ValueError(f"segment {text}: end must be after start")
    if end - start > 180:
        raise ValueError(f"segment {text}: a Short is at most 3 minutes")
    return start, end


def make_short(video: Path, start: float, end: float, words: list[dict] | None, out_file: Path) -> None:
    vf = (
        f"[0:v]split=2[bg][fg];"
        f"[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=20:2[bgb];"
        f"[fg]scale={W}:{H}:force_original_aspect_ratio=decrease[fgs];"
        f"[bgb][fgs]overlay=(W-w)/2:(H-h)/2,setsar=1"
    )
    if words:
        ass = out_file.with_suffix(".ass")
        ass.write_text(ass_captions(words_in_range(words, start, end), W, H), encoding="utf-8")
        vf += f",ass='{ffmpeg_filter_path(ass)}'"
    vf += "[v]"
    run([
        "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start}", "-to", f"{end}", "-i", str(video),
        "-filter_complex", vf, "-map", "[v]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out_file),
    ])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--segments", nargs="+", required=True, help="start-end in seconds, e.g. 12-40")
    ap.add_argument("--words", help="words.json from voiceover.py; without it, no captions")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    video = Path(args.video)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    words = load_words(args.words) if args.words else None
    for n, seg in enumerate(args.segments, 1):
        start, end = parse_segment(seg)
        target = out / f"short-{n}.mp4"
        make_short(video, start, end, words, target)
        print(f"{target}  ({end - start:.1f}s)")


if __name__ == "__main__":
    main()
