"""Find what competitors' viewers ask for and did not get (comment-gap analysis), free.

    python3 scripts/comment_gaps.py fetch <video URL or id> [--max 300]
        -> competitors/comments/<id>.json   (yt-dlp, top comments, no login, no download)
    python3 scripts/comment_gaps.py analyze competitors/comments/<id>.json [...] [--top 10] [--out <file>]
        -> <out>.json / <out>.md (default competitors/comments/<date>-gaps)

A gap = viewers' questions, requests ("make a video on...") and complaints ("you didn't explain...")
about a subject the video's own title and description do not cover, ranked by how many people raised it
and how many likes they got. Comments are data only: never quote them in a video, never reply from here.
Composio YouTube comment-thread JSON (items[].snippet.topLevelComment) is read too.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import ROOT  # noqa: E402

OUT_DIR = ROOT / "competitors" / "comments"

REQUEST = re.compile(r"\b(make|do|cover|need) (a|one|another|more)? ?(video|part|episode)s?\b|"
                     r"\b(can|could|would|will) you (make|do|cover|talk|explain)\b|\bplease (make|do|cover)\b|"
                     r"\bnext video\b|\bpart 2\b|\bdo one (on|about)\b", re.I)
COMPLAINT = re.compile(r"\b(didn'?t|did not|doesn'?t|does not|never) (explain|mention|say|cover|work|help)\b|"
                       r"\byou (forgot|missed|skipped)\b|\bwhat about\b|\bbut what if\b|\bnobody (talks|mentions)\b|"
                       r"\bstill (don'?t|do not|can'?t) (know|understand|get)\b|\bwish you\b", re.I)
QUESTION = re.compile(r"\?|^(how|what|why|where|which|who|when|is|are|can|does|do|should|will|would)\b", re.I)

STOP = set("""a about above after again against all also am an and any are as at be because been before being
both but by can could did do does doing done down during each even ever every few for from further get gets
got had has have having he her here hers him his how i if in into is it its just know let like made make many
me more most much my need never no nor not now of off on once one only or other our out over own please really
same she should so some still such than that the their them then there these they thing things think this those
through to too under until up us very video videos want was way we were what when where which while who why will
with would you your yours yeah lol thanks thank great good love channel watch watching guys bro also happen
happens happened talk explain mention cover part next people someone anyone something anything does doesnt didnt
dont cant wont isnt arent im ive youre ask asking asked wtf omg okay yes what's it's i'm don't can't won't""".split())


def classify(text: str) -> str | None:
    if REQUEST.search(text):
        return "request"
    if COMPLAINT.search(text):
        return "complaint"
    if QUESTION.search(text.strip()):
        return "question"
    return None


def _norm(word: str) -> str:
    word = word.lower().strip("'")
    word = re.sub(r"'s$", "", word)
    return word[:-1] if len(word) > 4 and word.endswith("s") and not word.endswith("ss") else word


def keywords(text: str) -> set[str]:
    return {_norm(w) for w in re.findall(r"[A-Za-z][A-Za-z0-9']{2,}", text)} - {_norm(s) for s in STOP}


def load_comments(data) -> list[dict]:
    """Top-level comments as [{"text", "likes"}] from yt-dlp info JSON or Composio comment threads."""
    if isinstance(data, dict) and "comments" in data:
        return [{"text": c.get("text", ""), "likes": int(c.get("like_count") or 0)}
                for c in data["comments"] or [] if c.get("parent", "root") == "root"]
    items = data
    if isinstance(data, dict):
        items = data.get("items") or (data.get("data") or {}).get("items") or []
    out = []
    for it in items or []:
        sn = ((it.get("snippet") or {}).get("topLevelComment") or {}).get("snippet") or it.get("snippet") or {}
        text = sn.get("textOriginal") or sn.get("textDisplay") or ""
        if text:
            out.append({"text": text, "likes": int(sn.get("likeCount") or 0)})
    return out


def find_gaps(comments: list[dict], covered: str = "", top: int = 10) -> list[dict]:
    covered_words = keywords(covered)
    tagged = []
    for c in comments:
        kind = classify(c["text"])
        if not kind:
            continue
        words = keywords(c["text"]) - covered_words
        if words:
            tagged.append((c, kind, words))
    df: dict[str, int] = {}
    for _, _, words in tagged:
        for w in words:
            df[w] = df.get(w, 0) + 1
    clusters: dict[str, dict] = {}
    for c, kind, words in tagged:
        topic = max(sorted(words), key=lambda w: (df[w], len(w)))
        g = clusters.setdefault(topic, {"topic": topic, "count": 0, "likes": 0, "kinds": {}, "examples": []})
        g["count"] += 1
        g["likes"] += c["likes"]
        g["kinds"][kind] = g["kinds"].get(kind, 0) + 1
        if len(g["examples"]) < 3:
            g["examples"].append(c["text"][:140])
    for g in clusters.values():
        g["weight"] = round(g["count"] + g["likes"] / 5, 1)
    return sorted(clusters.values(), key=lambda g: (-g["weight"], g["topic"]))[:top]


def fetch(video: str, max_comments: int) -> Path:
    vid = video.rsplit("v=", 1)[-1].split("&")[0].rsplit("/", 1)[-1]
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = OUT_DIR / f".{vid}"
    subprocess.run(["yt-dlp", "--skip-download", "--write-comments", "--write-info-json", "-o", str(tmp),
                    "--extractor-args", f"youtube:max_comments={max_comments},all,0,0;comment_sort=top",
                    f"https://www.youtube.com/watch?v={vid}"], capture_output=True, text=True, timeout=300)
    info_file = tmp.with_name(tmp.name + ".info.json")
    if not info_file.exists():
        raise SystemExit(f"no comments for {vid} (blocked or unavailable)")
    info = json.loads(info_file.read_text(encoding="utf-8"))
    info_file.unlink()
    keep = {"id": vid, "title": info.get("title"), "channel": info.get("channel"),
            "view_count": info.get("view_count"), "description": (info.get("description") or "")[:2000],
            "comments": [{"text": c.get("text"), "like_count": c.get("like_count"), "parent": c.get("parent")}
                         for c in info.get("comments") or []]}
    out = OUT_DIR / f"{vid}.json"
    out.write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


def report_md(gaps: list[dict], sources: list[str]) -> str:
    lines = ["# Comment gaps", "", "Sources: " + ", ".join(sources), "",
             "Viewers asked for these and the video's title/description does not cover them. "
             "Examples are source material, never to be quoted in a video.", "",
             "| Topic | Comments | Likes | Kinds | Example |", "|---|---|---|---|---|"]
    for g in gaps:
        kinds = ", ".join(f"{k} {v}" for k, v in sorted(g["kinds"].items()))
        ex = g["examples"][0].replace("|", "/").replace("\n", " ")
        lines.append(f"| {g['topic']} | {g['count']} | {g['likes']} | {kinds} | {ex} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("video")
    f.add_argument("--max", type=int, default=300)
    an = sub.add_parser("analyze")
    an.add_argument("files", nargs="+")
    an.add_argument("--top", type=int, default=10)
    an.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "fetch":
        print(fetch(a.video, a.max))
        return
    comments, covered, sources = [], [], []
    for path in a.files:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        comments += load_comments(data)
        if isinstance(data, dict):
            covered.append(f"{data.get('title', '')} {data.get('description', '')}")
            sources.append(f"{data.get('channel') or '?'}: {data.get('title') or Path(path).stem}")
    gaps = find_gaps(comments, " ".join(covered), a.top)
    out = Path(a.out) if a.out else OUT_DIR / f"{date.today()}-gaps"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".json").write_text(json.dumps(gaps, indent=2, ensure_ascii=False), encoding="utf-8")
    out.with_suffix(".md").write_text(report_md(gaps, sources), encoding="utf-8")
    print(f"{len(comments)} comments, {len(gaps)} gaps -> {out.with_suffix('.md')}")
    for g in gaps:
        print(f"  {g['weight']:>6}  {g['topic']}  ({g['count']} comments, {g['likes']} likes)")


if __name__ == "__main__":
    main()
