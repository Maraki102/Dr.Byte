"""Free voiceover with edge-tts, plus word timings and captions (no Whisper needed).

    python scripts/voiceover.py script.txt videos/<slug>/   (defaults = Dr. Byte voice: Brian, +4%, -6Hz)

Shorts (fast, no silence): add --short. It uses ElevenLabs when ELEVENLABS_API_KEY is set (free tier, ELEVENLABS_VOICE_ID
optional), otherwise edge-tts at +15%, and then cuts every pause longer than 0.15 s down to ~0.06 s with FFmpeg
(silencedetect + cut; the word timings are shifted to match, so captions stay in sync).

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


def elevenlabs(text: str, out_dir: Path) -> tuple[Path, list[dict]]:
    """Free-tier ElevenLabs with character timings -> word timings. Needs ELEVENLABS_API_KEY."""
    import base64
    import urllib.request

    key = os.environ["ELEVENLABS_API_KEY"]
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB")  # default premade voice "Adam"
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2"}).encode()
    req = urllib.request.Request(url, body, {"xi-api-key": key, "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req, timeout=120))
    out_dir.mkdir(parents=True, exist_ok=True)
    audio_path = out_dir / "voice.mp3"
    audio_path.write_bytes(base64.b64decode(data["audio_base64"]))
    al = data["alignment"]
    chars, starts, ends = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words, cur, ws, we = [], "", None, 0.0
    for c, a, b in zip(chars, starts, ends):
        if c.isspace():
            if cur:
                words.append({"word": cur, "start": round(ws, 3), "end": round(we, 3)})
            cur, ws = "", None
        else:
            ws = a if ws is None else ws
            cur, we = cur + c, b
    if cur:
        words.append({"word": cur, "start": round(ws, 3), "end": round(we, 3)})
    return audio_path, words


def tighten(audio: Path, words: list[dict], min_gap: float = 0.15, keep: float = 0.06) -> list[dict]:
    """Cut pauses > min_gap to `keep` seconds (FFmpeg), shift word timings, rewrite the mp3 in place."""
    import re
    import subprocess

    log = subprocess.run(["ffmpeg", "-i", str(audio), "-af", f"silencedetect=noise=-35dB:d={min_gap}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    cuts = [(a + keep / 2, b - keep / 2) for a, b in zip(starts, ends) if b - a > min_gap + keep]  # removed spans
    if not cuts:
        return words
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio)],
                                 capture_output=True, text=True).stdout)
    keep_spans, t = [], 0.0
    for a, b in cuts:
        keep_spans.append((t, a))
        t = b
    keep_spans.append((t, total))
    sel = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in keep_spans)
    tmp = audio.with_suffix(".tight.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-af", f"aselect='{sel}',asetpts=N/SR/TB",
                    "-b:a", "192k", str(tmp)], check=True)
    tmp.replace(audio)

    def shift(x: float) -> float:
        return round(x - sum(min(x, b) - a for a, b in cuts if x > a), 3)

    return [{"word": w["word"], "start": shift(w["start"]), "end": shift(w["end"])} for w in words]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", help="text file with only the words to be spoken")
    ap.add_argument("out_dir")
    ap.add_argument("--voice", default="en-US-BrianMultilingualNeural")  # Dr. Byte voice, chosen 15.12.2026
    ap.add_argument("--rate", default="+4%")
    ap.add_argument("--pitch", default="-6Hz")
    ap.add_argument("--short", action="store_true", help="fast Shorts voice: +15%% (or ElevenLabs) and no long pauses")
    args = ap.parse_args()

    text = Path(args.script).read_text(encoding="utf-8").strip()
    out = Path(args.out_dir)
    if args.short and os.environ.get("ELEVENLABS_API_KEY"):
        audio, words = elevenlabs(text, out)
        print("voice engine: ElevenLabs")
    else:
        rate = "+15%" if args.short and args.rate == "+4%" else args.rate
        audio, words = synthesize(text, args.voice, rate, args.pitch, out)
        print(f"voice engine: edge-tts {rate}")
    if args.short:
        words = tighten(audio, words)
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "captions.srt").write_text(srt_captions(words), encoding="utf-8")
    print(f"voice: {audio}  words: {len(words)}  length: {words[-1]['end']:.1f}s")


if __name__ == "__main__":
    main()
