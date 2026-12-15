"""Shared helpers for the autopilot scripts: word timings, dynamic captions, ffmpeg."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60] or "video"


def load_words(path: str | Path) -> list[dict]:
    """Words as [{"word": str, "start": seconds, "end": seconds}, ...]."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def words_in_range(words: list[dict], start: float, end: float) -> list[dict]:
    """Words inside [start, end), shifted so the range starts at 0."""
    out = []
    for w in words:
        if w["start"] >= start and w["end"] <= end:
            out.append({"word": w["word"], "start": w["start"] - start, "end": w["end"] - start})
    return out


def group_words(words: list[dict], size: int = 3) -> list[list[dict]]:
    """Short caption groups; a group also ends at sentence punctuation or a spoken pause."""
    groups: list[list[dict]] = []
    cur: list[dict] = []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        pause = nxt is not None and nxt["start"] - w["end"] > 0.35  # edge-tts drops punctuation; pauses mark it
        if len(cur) >= size or pause or re.search(r"[.!?,;:]$", w["word"]):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def _ass_time(t: float) -> str:
    t = max(t, 0.0)
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _ass_escape(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")")


def ass_captions(words: list[dict], width: int, height: int, *, margin_v: int | None = None,
                 font: str = "DejaVu Sans", size: int | None = None) -> str:
    """Word-by-word captions: each group stays on screen, the spoken word turns yellow."""
    size = size or round(height * 0.055)
    # keep captions above the bottom 20% (YouTube / TikTok buttons) per shorts/FORMULA.md
    margin_v = margin_v if margin_v is not None else round(height * 0.24)
    head = (
        "[Script Info]\nScriptType: v4.00+\n"
        f"PlayResX: {width}\nPlayResY: {height}\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Cap,{font},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,"
        f"-1,0,0,0,100,100,0,0,1,{max(3, size // 12)},2,2,60,60,{margin_v},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    lines = []
    for group in group_words(words):
        for i, w in enumerate(group):
            end = group[i + 1]["start"] if i + 1 < len(group) else w["end"]
            parts = []
            for j, other in enumerate(group):
                txt = _ass_escape(other["word"].upper())
                parts.append("{\\c&H00E6FF&\\fscx110\\fscy110}" + txt + "{\\r}" if j == i else txt)
            lines.append(f"Dialogue: 0,{_ass_time(w['start'])},{_ass_time(end)},Cap,,0,0,0,,{' '.join(parts)}")
    return head + "\n".join(lines) + "\n"


def srt_captions(words: list[dict]) -> str:
    def ts(t: float) -> str:
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

    blocks = []
    for n, group in enumerate(group_words(words, size=7), 1):
        text = " ".join(w["word"] for w in group)
        blocks.append(f"{n}\n{ts(group[0]['start'])} --> {ts(group[-1]['end'])}\n{text}\n")
    return "\n".join(blocks)


def run(cmd: list[str]) -> None:
    """Run a command, raising with its stderr tail on failure."""
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"{cmd[0]} failed:\n{res.stderr[-1500:]}")


def media_duration(path: str | Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def ffmpeg_filter_path(path: str | Path) -> str:
    """Escape a path for use inside an ffmpeg filter argument."""
    return str(path).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
