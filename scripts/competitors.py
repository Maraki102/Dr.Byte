"""Free competitor research: find a channel's outlier videos (views far above its own median).

    python scripts/competitors.py fetch "https://www.youtube.com/@mkbhd" --limit 60
    python scripts/competitors.py ingest stats.json --channel "@mkbhd"     # JSON from the YouTube Data API

`fetch` lists the channel with yt-dlp (no download, free). YouTube does not give view counts for the
Shorts tab in a flat listing, and from cloud servers it usually blocks per-video pages and captions
("confirm you're not a bot"); those gaps are recorded, never guessed. `ingest` reads the JSON of
Composio YOUTUBE_GET_VIDEO_DETAILS_BATCH (or the raw Data API videos.list) instead, which has exact
views for Shorts too.

Writes competitors/<channel>/<date>.json and a readable <date>.md with the outlier table, title
patterns and whatever hook text (first ~15 s of captions) could be fetched.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import ROOT, slugify  # noqa: E402

OUT_DIR = ROOT / "competitors"
SHORT_MAX_S = 180


def iso_duration(value: str | None) -> int | None:
    """'PT1M5S' -> 65."""
    if not value:
        return None
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", value)
    if not m:
        return None
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s


def kind_of(duration: int | None, hint: str | None = None) -> str:
    if hint in ("short", "long"):
        return hint
    return "short" if duration is not None and duration <= SHORT_MAX_S else "long"


def find_outliers(videos: list[dict], min_score: float = 2.0) -> list[dict]:
    """Score each video against the median of its own kind (Shorts vs long). Adds 'score'."""
    for kind in ("short", "long"):
        group = [v for v in videos if v["kind"] == kind and v.get("views") is not None]
        if len(group) < 3:
            continue
        med = statistics.median(v["views"] for v in group) or 1
        for v in group:
            v["score"] = round(v["views"] / med, 2)
            v["median_of_kind"] = med
    hits = [v for v in videos if v.get("score", 0) >= min_score]
    return sorted(hits, key=lambda v: v["score"], reverse=True)


CURIOSITY = {"secret", "why", "how", "nobody", "never", "stop", "truth", "actually", "mistake", "wrong",
             "hidden", "really", "this", "finally", "worst", "best", "vs", "tested", "dont", "don't"}


def title_features(title: str) -> dict:
    words = re.findall(r"[\w'%$]+", title)
    low = [w.lower() for w in words]
    return {
        "chars": len(title),
        "words": len(words),
        "number": bool(re.search(r"\d", title)),
        "question": title.strip().endswith("?"),
        "you": any(w in ("you", "your", "you're") for w in low),
        "i_me": any(w in ("i", "i'm", "i've", "me", "my") for w in low),
        "caps_word": any(w.isupper() and len(w) > 2 for w in words),
        "curiosity_words": sorted({w for w in low if w in CURIOSITY}),
        "ellipsis_or_dash": "..." in title or " - " in title or "—" in title,
    }


def _flat_listing(url: str, limit: int) -> list[dict]:
    res = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", str(limit), "-J", url],
                         capture_output=True, text=True, timeout=300)
    if res.returncode != 0 or not res.stdout.strip():
        raise RuntimeError((res.stderr or "no output").strip().splitlines()[-1])
    return json.loads(res.stdout).get("entries") or []


def fetch_channel(channel: str, limit: int) -> tuple[list[dict], dict, list[str]]:
    base = channel.rstrip("/")
    base = re.sub(r"/(videos|shorts|streams|featured)$", "", base)
    if base.startswith("@"):
        base = "https://www.youtube.com/" + base
    videos, gaps, info = [], [], {"channel_url": base}
    for tab, kind in (("videos", "long"), ("shorts", "short")):
        try:
            entries = _flat_listing(f"{base}/{tab}", limit)
        except Exception as exc:
            gaps.append(f"{tab}: listing failed ({exc})")
            continue
        missing = 0
        for e in entries:
            views = e.get("view_count")
            missing += views is None
            videos.append({"id": e.get("id"), "title": e.get("title") or "", "views": views,
                           "duration": e.get("duration"), "kind": kind,
                           "url": f"https://www.youtube.com/{'shorts/' if kind == 'short' else 'watch?v='}{e.get('id')}"})
        if missing:
            gaps.append(f"{tab}: {missing} of {len(entries)} without view counts "
                        "(use Composio YOUTUBE_GET_VIDEO_DETAILS_BATCH + `ingest` for exact numbers)")
    return videos, info, gaps


def parse_api_json(data) -> list[dict]:
    """Accept Composio or raw YouTube Data API videos.list output."""
    if isinstance(data, dict):
        for key in ("items", "data", "response_data", "results"):
            if key in data:
                return parse_api_json(data[key])
        return []
    videos = []
    for item in data or []:
        if not isinstance(item, dict):
            continue
        sn, st, cd = item.get("snippet", {}), item.get("statistics", {}), item.get("contentDetails", {})
        vid = item.get("id") if isinstance(item.get("id"), str) else (item.get("id") or {}).get("videoId")
        dur = iso_duration(cd.get("duration"))
        views = st.get("viewCount")
        videos.append({"id": vid, "title": sn.get("title", ""), "views": int(views) if views is not None else None,
                       "likes": int(st["likeCount"]) if st.get("likeCount") else None,
                       "comments": int(st["commentCount"]) if st.get("commentCount") else None,
                       "duration": dur, "kind": kind_of(dur), "published": sn.get("publishedAt"),
                       "channel": sn.get("channelTitle"),
                       "description_start": (sn.get("description") or "")[:300],
                       "url": f"https://www.youtube.com/watch?v={vid}"})
    return videos


def hook_text(video_url: str, seconds: float = 15.0) -> str | None:
    """First seconds of English captions via yt-dlp; None when YouTube refuses (common from the cloud)."""
    with tempfile.TemporaryDirectory() as tmp:
        res = subprocess.run(["yt-dlp", "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs",
                              "en.*,en", "--sub-format", "json3", "-o", f"{tmp}/s", video_url],
                             capture_output=True, text=True, timeout=120)
        files = list(Path(tmp).glob("*.json3"))
        if res.returncode != 0 or not files:
            return None
        events = json.loads(files[0].read_text()).get("events", [])
    words = [seg.get("utf8", "") for ev in events if ev.get("tStartMs", 0) <= seconds * 1000
             for seg in ev.get("segs") or []]
    text = " ".join("".join(words).split())
    return text or None


def write_report(name: str, videos: list[dict], gaps: list[str], hooks: int, source: str) -> Path:
    outliers = find_outliers(videos)
    for v in outliers[:hooks]:
        v["hook_15s"] = hook_text(v["url"]) if v.get("url") else None
        if v["hook_15s"] is None:
            gaps.append(f"no captions for {v['id']} (blocked or none); paste them or use the transcript MCP")
    for v in outliers:
        v["title_features"] = title_features(v["title"])
    folder = OUT_DIR / slugify(name.lstrip("@").split("/")[-1] or "channel")
    folder.mkdir(parents=True, exist_ok=True)
    stamp = date.today().isoformat()
    payload = {"channel": name, "date": stamp, "source": source, "videos_scanned": len(videos),
               "with_views": sum(v.get("views") is not None for v in videos), "gaps": gaps,
               "missing_view_ids": [v["id"] for v in videos if v.get("views") is None and v.get("id")],
               "outliers": outliers}
    (folder / f"{stamp}.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False))

    lines = [f"# Outliers: {name} ({stamp})", "",
             f"Source: {source}. Scanned {payload['videos_scanned']} videos, {payload['with_views']} with view counts.",
             "Score = views / median views of the same kind (Shorts vs long) on this channel.", ""]
    if outliers:
        lines += ["| Score | Views | Kind | Len | Title |", "|---|---|---|---|---|"]
        for v in outliers:
            title = v["title"].replace("|", "/")
            lines.append(f"| {v['score']}x | {v['views']:,} | {v['kind']} | {v.get('duration') or '?'}s | "
                         f"[{title}]({v['url']}) |")
    else:
        lines.append("No outliers found (need at least 3 videos with view counts per kind, score >= 2).")
    hooks_found = [v for v in outliers if v.get("hook_15s")]
    if hooks_found:
        lines += ["", "## Opening lines (captions, first ~15 s) - for pattern study only, never to copy", ""]
        lines += [f"- **{v['title']}**: {v['hook_15s']}" for v in hooks_found]
    if payload["missing_view_ids"]:
        lines += ["", f"IDs without view counts ({len(payload['missing_view_ids'])}), for "
                  "YOUTUBE_GET_VIDEO_DETAILS_BATCH (part snippet,statistics,contentDetails):",
                  ", ".join(payload["missing_view_ids"])]
    if gaps:
        lines += ["", "## Gaps (not guessed)", ""] + [f"- {g}" for g in gaps]
    md = folder / f"{stamp}.md"
    md.write_text("\n".join(lines) + "\n")
    return md


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="list a channel with yt-dlp")
    f.add_argument("channel", help="channel URL or @handle")
    f.add_argument("--limit", type=int, default=60, help="videos per tab")
    f.add_argument("--hooks", type=int, default=5, help="try captions for the top N outliers")
    i = sub.add_parser("ingest", help="read YouTube Data API / Composio JSON")
    i.add_argument("json_file")
    i.add_argument("--channel", required=True)
    i.add_argument("--hooks", type=int, default=5)
    args = ap.parse_args()

    if args.cmd == "fetch":
        videos, _, gaps = fetch_channel(args.channel, args.limit)
        md = write_report(args.channel, videos, gaps, args.hooks, "yt-dlp flat listing")
    else:
        videos = parse_api_json(json.loads(Path(args.json_file).read_text()))
        md = write_report(args.channel, videos, [], args.hooks, "YouTube Data API")
    print(f"report: {md}")
    print(md.read_text())


if __name__ == "__main__":
    main()
