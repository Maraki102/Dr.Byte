"""Comments and dubbing tool.

1) Comments: turn the comment threads of a video into a reply sheet.
   The comments are fetched by Claude with Composio (YOUTUBE_LIST_COMMENT_THREADS2) and saved as JSON:

       python scripts/comments_dub.py comments --in logs/comments-<videoId>.json --video-id <videoId>

   Writes logs/replies-<videoId>-<date>.md: questions first, then the most liked, each with an empty
   "Reply:" line. Claude drafts the replies in Dr. Byte's voice; nothing is posted until Maria says yes
   to the exact replies, and then Claude posts them with YOUTUBE_CREATE_COMMENT_REPLY.

2) Dub: give a finished video a new voice in another language with free edge-tts.
   Claude translates the script into translated.txt first (no paid API), then:

       python scripts/comments_dub.py dub videos/<slug>/final.mp4 --text videos/<slug>/es/translated.txt \
           --voice es-ES-AlvaroNeural --out videos/<slug>/es/

   Writes dubbed.mp4 (new voice, original music kept quietly underneath) and captions.srt for upload.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voiceover import synthesize  # noqa: E402
from ytlib import ROOT, media_duration, run, srt_captions  # noqa: E402


def _threads(data) -> list[dict]:
    """Accept the raw API response, Composio's wrapper, or a plain list."""
    if isinstance(data, dict):
        for key in ("items", "data", "response_data"):
            if key in data:
                return _threads(data[key])
        return []
    return data if isinstance(data, list) else []


def parse_comments(data) -> list[dict]:
    out = []
    for t in _threads(data):
        top = t.get("snippet", {}).get("topLevelComment", t)
        s = top.get("snippet", {})
        text = s.get("textOriginal") or s.get("textDisplay") or ""
        out.append({
            "thread_id": t.get("id") or top.get("id"),
            "author": s.get("authorDisplayName", "?"),
            "text": re.sub(r"\s+", " ", text).strip(),
            "likes": int(s.get("likeCount", 0)),
            "replies": int(t.get("snippet", {}).get("totalReplyCount", 0)),
            "question": "?" in text,
        })
    return sorted(out, key=lambda c: (not c["question"], -c["likes"]))


def reply_sheet(comments: list[dict], video_id: str) -> str:
    lines = [f"# Replies for {video_id} ({dt.date.today().isoformat()})", "",
             "Draft replies below. Nothing is posted until Maria approves these exact words.", ""]
    for n, c in enumerate(comments, 1):
        tag = "❓ " if c["question"] else ""
        lines += [f"## {n}. {tag}{c['author']} · 👍 {c['likes']} · replies {c['replies']}",
                  f"thread: `{c['thread_id']}`", "", f"> {c['text']}", "", "Reply: ", ""]
    return "\n".join(lines)


def cmd_comments(args) -> None:
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    comments = parse_comments(data)
    out = ROOT / "logs" / f"replies-{args.video_id}-{dt.date.today().isoformat()}.md"
    out.write_text(reply_sheet(comments, args.video_id), encoding="utf-8")
    print(f"{len(comments)} comments, {sum(c['question'] for c in comments)} questions -> {out}")


def atempo_chain(factor: float) -> str:
    """ffmpeg atempo accepts 0.5..2.0 per stage."""
    stages = []
    while factor > 2.0:
        stages.append(2.0)
        factor /= 2.0
    while factor < 0.5:
        stages.append(0.5)
        factor /= 0.5
    stages.append(factor)
    return ",".join(f"atempo={s:.4f}" for s in stages)


def cmd_dub(args) -> None:
    out = Path(args.out)
    text = Path(args.text).read_text(encoding="utf-8").strip()
    voice, words = synthesize(text, args.voice, args.rate, "+0Hz", out)
    video_len = media_duration(args.video)
    voice_len = media_duration(voice)
    speed = voice_len / video_len
    if speed > 1.25:
        print(f"warning: the translation is {speed:.2f}x too long; shorten translated.txt for a natural pace")
    tempo = atempo_chain(max(speed, 1.0))  # only speed up; a shorter voice just ends early
    scale = 1 / max(speed, 1.0)
    words = [{"word": w["word"], "start": w["start"] * scale, "end": w["end"] * scale} for w in words]
    (out / "captions.srt").write_text(srt_captions(words), encoding="utf-8")
    graph = (f"[1:a]{tempo}[v];[0:a]volume={args.bed}[b];[b][v]amix=inputs=2:duration=first:normalize=0[a]"
             if not args.no_bed else f"[1:a]{tempo}[a]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", args.video, "-i", str(voice),
         "-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "160k", "-shortest", str(out / "dubbed.mp4")])
    print(f"dubbed: {out / 'dubbed.mp4'}  captions: {out / 'captions.srt'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("comments")
    c.add_argument("--in", dest="input", required=True)
    c.add_argument("--video-id", required=True)
    d = sub.add_parser("dub")
    d.add_argument("video")
    d.add_argument("--text", required=True)
    d.add_argument("--voice", required=True, help="e.g. es-ES-AlvaroNeural, de-DE-ConradNeural")
    d.add_argument("--rate", default="+0%")
    d.add_argument("--bed", type=float, default=0.15, help="volume of the original sound under the new voice")
    d.add_argument("--no-bed", action="store_true", help="drop the original sound completely")
    d.add_argument("--out", required=True)
    args = ap.parse_args()
    (cmd_comments if args.cmd == "comments" else cmd_dub)(args)


if __name__ == "__main__":
    main()
