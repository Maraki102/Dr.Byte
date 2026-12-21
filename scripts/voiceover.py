"""Voiceover with word timings and captions (no Whisper needed). Fast, pause-free delivery for Shorts.

    python scripts/voiceover.py script.txt videos/<slug>/   (default: Dr. Byte voice Brian, +15%, -6Hz, pauses cut)

Engine (--engine auto): ElevenLabs when ELEVENLABS_API_KEY is set (optional ELEVENLABS_VOICE_ID), else the free
edge-tts. Any ElevenLabs error falls back to edge-tts. Free tier only: Maria sets the key herself; a paid plan
would spend credits, so nothing else in this repo calls it.
Pauses: gaps between words longer than --max-gap (default 0.10 s) are cut out of the audio with FFmpeg and every
word time is shifted to match, so captions stay exactly in sync. Leading and trailing silence is trimmed too.

Writes voice.mp3 (tight), voice.raw.mp3 (untouched), words.json (every word with start/end in seconds), captions.srt.
List voices: python -m edge_tts --list-voices
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.request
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


def attach_punctuation(words: list[dict], text: str) -> list[dict]:
    """edge-tts word timings come without punctuation; copy it back from the script (1:1 token match only)
    so captions can break at sentence ends."""
    toks = text.split()
    if len(toks) != len(words):
        return words
    return [{**w, "word": t} for w, t in zip(words, toks)]


def words_from_alignment(al: dict) -> list[dict]:
    """ElevenLabs character alignment -> words (split on whitespace)."""
    chars = al["characters"]
    starts = al["character_start_times_seconds"]
    ends = al["character_end_times_seconds"]
    words: list[dict] = []
    cur, a, b = "", None, None
    for ch, st, en in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append({"word": cur, "start": round(a, 3), "end": round(b, 3)})
            cur, a, b = "", None, None
            continue
        if a is None:
            a = st
        cur += ch
        b = en
    if cur:
        words.append({"word": cur, "start": round(a, 3), "end": round(b, 3)})
    return words


def synthesize_elevenlabs(text: str, out_dir: Path, speed: float = 1.15) -> tuple[Path, list[dict]]:
    key = os.environ["ELEVENLABS_API_KEY"]
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB")
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.4, "similarity_boost": 0.75, "speed": speed}}).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128",
        data=body, headers={"xi-api-key": key, "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req, timeout=120))
    out_dir.mkdir(parents=True, exist_ok=True)
    audio_path = out_dir / "voice.mp3"
    audio_path.write_bytes(base64.b64decode(data["audio_base64"]))
    return audio_path, words_from_alignment(data["alignment"])


def tighten_plan(words: list[dict], max_gap: float = 0.10, pad: float = 0.04, tail: float = 0.12):
    """Return (cut_intervals, new_words): the silences to delete and the words re-timed after the cuts."""
    cuts: list[tuple[float, float]] = []
    if words[0]["start"] > pad:
        cuts.append((0.0, words[0]["start"] - pad))
    for a, b in zip(words, words[1:]):
        gap = b["start"] - a["end"]
        if gap > max_gap:
            cut = gap - max_gap
            cuts.append((a["end"] + max_gap / 2, a["end"] + max_gap / 2 + cut))
    end_keep = words[-1]["end"] + tail

    def shift(t: float) -> float:
        return t - sum(min(t, e) - s for s, e in cuts if t > s)

    new = [{"word": w["word"], "start": round(shift(w["start"]), 3), "end": round(shift(w["end"]), 3)} for w in words]
    return cuts, new, shift(end_keep)


def tighten_audio(src: Path, dst: Path, words: list[dict], max_gap: float = 0.10) -> list[dict]:
    cuts, new_words, new_end = tighten_plan(words, max_gap)
    expr = "+".join(f"between(t,{s:.4f},{e:.4f})" for s, e in cuts) or "0"
    af = f"aselect='not({expr})',asetpts=N/SR/TB,atrim=0:{new_end:.3f},silenceremove=stop_periods=-1:stop_duration=0.4:stop_threshold=-45dB"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-af", af,
                    "-c:a", "libmp3lame", "-q:a", "2", str(dst)], check=True)
    return new_words


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", help="text file with only the words to be spoken")
    ap.add_argument("out_dir")
    ap.add_argument("--voice", default="en-US-BrianMultilingualNeural")  # Dr. Byte voice, chosen 15.12.2026
    ap.add_argument("--rate", default="+15%")  # faster delivery for Shorts (Maria, 21.12.2026); was +4%
    ap.add_argument("--pitch", default="-6Hz")
    ap.add_argument("--engine", choices=["auto", "edge", "elevenlabs"], default="auto")
    ap.add_argument("--max-gap", type=float, default=0.10, help="longest silence kept between words (s)")
    ap.add_argument("--keep-pauses", action="store_true", help="do not cut pauses (long videos)")
    args = ap.parse_args()

    text = Path(args.script).read_text(encoding="utf-8").strip()
    out = Path(args.out_dir)
    engine = args.engine
    if engine == "auto":
        engine = "elevenlabs" if os.environ.get("ELEVENLABS_API_KEY") else "edge"
    audio = words = None
    if engine == "elevenlabs":
        try:
            audio, words = synthesize_elevenlabs(text, out)
        except Exception as exc:  # no quota, bad voice id, network: stay free
            print(f"ElevenLabs failed ({str(exc)[:120]}), using edge-tts", file=sys.stderr)
            engine = "edge"
    if audio is None:
        audio, words = synthesize(text, args.voice, args.rate, args.pitch, out)
    if not args.keep_pauses:
        raw = out / "voice.raw.mp3"
        audio.replace(raw)
        words = tighten_audio(raw, audio, words, args.max_gap)
    words = attach_punctuation(words, text)
    print(f"engine: {engine}")
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "captions.srt").write_text(srt_captions(words), encoding="utf-8")
    print(f"voice: {audio}  words: {len(words)}  length: {words[-1]['end']:.1f}s")


if __name__ == "__main__":
    main()
