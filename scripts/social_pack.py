"""Cross-platform text pack for the vertical Shorts (YouTube Shorts, TikTok, Instagram Reels).

    python scripts/social_pack.py build shorts/<slug>/ --words videos/<slug>/words.json --segments 12-41 63-95 120-150
    # ... fill the empty fields in shorts/<slug>/social.json (Dr. Byte voice, English) ...
    python scripts/social_pack.py check shorts/<slug>/

`build` writes social.json with one entry per Short: file name, length, the words actually spoken in the
first ~2 seconds (so the written hook matches the audio), and empty fields to fill. `check` validates the
filled pack against platform limits and writes the copy-paste sheet social.md. Exit code 1 if anything fails.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import load_words, words_in_range  # noqa: E402

FIELDS = ["on_screen_hook", "yt_title", "yt_description", "tiktok_caption", "reels_caption",
          "hashtags", "first_comment", "cover_text", "loop_line"]
LIMITS = {"yt_title": 100, "tiktok_caption": 2200, "reels_caption": 2200, "first_comment": 500}


def parse_seg(text: str) -> tuple[float, float]:
    a, b = (float(x) for x in text.split("-"))
    if b <= a:
        raise ValueError(f"bad segment {text}")
    return a, b


def spoken_opening(words: list[dict], start: float, end: float, seconds: float = 2.0) -> str:
    seg = words_in_range(words, start, min(end, start + seconds))
    return " ".join(w["word"] for w in seg).strip()


def build(folder: Path, words_file: Path, segments: list[str]) -> Path:
    words = load_words(words_file)
    shorts = []
    for i, s in enumerate(segments, 1):
        a, b = parse_seg(s)
        entry = {"short": i, "file": f"short-{i}.mp4", "segment": s, "seconds": round(b - a, 1),
                 "spoken_first_2s": spoken_opening(words, a, b)}
        entry.update({f: ([] if f == "hashtags" else "") for f in FIELDS})
        shorts.append(entry)
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / "social.json"
    out.write_text(json.dumps({"shorts": shorts}, indent=2, ensure_ascii=False))
    return out


def problems(entry: dict) -> list[str]:
    out = []
    for f in FIELDS:
        if not entry.get(f):
            out.append(f"{f} is empty")
    for f, limit in LIMITS.items():
        if len(entry.get(f) or "") > limit:
            out.append(f"{f} is {len(entry[f])} chars (limit {limit})")
    hook = entry.get("on_screen_hook") or ""
    if len(hook.split()) > 8:
        out.append("on_screen_hook over 8 words (must read in under a second)")
    if len((entry.get("cover_text") or "").split()) > 5:
        out.append("cover_text over 5 words")
    tags = entry.get("hashtags") or []
    if not 3 <= len(tags) <= 5:
        out.append(f"{len(tags)} hashtags (use 3-5)")
    if any(not re.fullmatch(r"#\w+", t) for t in tags):
        out.append("hashtags must look like #word (no spaces)")
    if "#shorts" not in (entry.get("yt_title", "") + " " + entry.get("yt_description", "")).lower():
        out.append("#shorts missing from YouTube title/description")
    for f in ("tiktok_caption", "reels_caption"):
        if re.search(r"\b(hey guys|link in bio|last chance|only today)\b", entry.get(f) or "", re.I):
            out.append(f"{f}: filler or fake urgency")
    return out


def check(folder: Path) -> int:
    data = json.loads((folder / "social.json").read_text())
    md, bad = ["# Social pack: YouTube Shorts / TikTok / Instagram Reels", ""], 0
    for e in data["shorts"]:
        issues = problems(e)
        bad += bool(issues)
        tags = " ".join(e.get("hashtags") or [])
        md += [f"## Short {e['short']} - `{e['file']}` ({e['seconds']} s)", "",
               f"Spoken in the first 2 s: \"{e['spoken_first_2s']}\"", "",
               f"**On-screen hook (0-1 s):** {e['on_screen_hook']}", f"**Cover text:** {e['cover_text']}",
               f"**Loop line (last second, leads back to the start):** {e['loop_line']}", "",
               "**YouTube Shorts**", f"- Title: {e['yt_title']}", f"- Description: {e['yt_description']}", "",
               "**TikTok**", "```", f"{e['tiktok_caption']} {tags}".strip(), "```", "",
               "**Instagram Reels**", "```", f"{e['reels_caption']}\n\n{tags}".strip(), "```", "",
               f"**First comment (pin):** {e['first_comment']}", ""]
        if issues:
            md += ["> Not ready: " + "; ".join(issues), ""]
            print(f"short {e['short']}: " + "; ".join(issues))
    (folder / "social.md").write_text("\n".join(md))
    print(f"social sheet: {folder / 'social.md'}  ({len(data['shorts']) - bad}/{len(data['shorts'])} ready)")
    return 1 if bad else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("folder")
    b.add_argument("--words", required=True)
    b.add_argument("--segments", nargs="+", required=True)
    c = sub.add_parser("check")
    c.add_argument("folder")
    args = ap.parse_args()
    if args.cmd == "build":
        print(f"skeleton: {build(Path(args.folder), Path(args.words), args.segments)}")
    else:
        sys.exit(check(Path(args.folder)))


if __name__ == "__main__":
    main()
