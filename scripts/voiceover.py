"""Free voiceover with edge-tts, plus word timings and captions (no Whisper needed).

    python scripts/voiceover.py script.txt videos/<slug>/   (defaults = Dr. Byte voice: Brian, +4%, -6Hz)

Writes voice.mp3, words.json (every word with its start/end in seconds) and captions.srt.
List voices: python -m edge_tts --list-voices
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import srt_captions  # noqa: E402

TICKS = 10_000_000  # edge-tts offsets are in 100-nanosecond units


def synthesize(text: str, voice: str, rate: str, pitch: str, out_dir: Path) -> tuple[Path, list[dict]]:
    import edge_tts

    out_dir.mkdir(parents=True, exist_ok=True)
    audio_path = out_dir / "voice.mp3"
    words: list[dict] = []
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")  # aiohttp ignores it otherwise
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy)
    with open(audio_path, "wb") as audio:
        for chunk in comm.stream_sync():
            if chunk["type"] == "audio":
                audio.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / TICKS
                words.append({"word": chunk["text"], "start": round(start, 3),
                              "end": round(start + chunk["duration"] / TICKS, 3)})
    if not words:
        raise RuntimeError("edge-tts returned no word timings")
    return audio_path, words


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", help="text file with only the words to be spoken")
    ap.add_argument("out_dir")
    ap.add_argument("--voice", default="en-US-BrianMultilingualNeural")  # Dr. Byte voice, chosen 15.12.2026
    ap.add_argument("--rate", default="+4%")
    ap.add_argument("--pitch", default="-6Hz")
    args = ap.parse_args()

    text = Path(args.script).read_text(encoding="utf-8").strip()
    out = Path(args.out_dir)
    audio, words = synthesize(text, args.voice, args.rate, args.pitch, out)
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "captions.srt").write_text(srt_captions(words), encoding="utf-8")
    print(f"voice: {audio}  words: {len(words)}  length: {words[-1]['end']:.1f}s")


if __name__ == "__main__":
    main()
