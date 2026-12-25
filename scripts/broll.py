"""Free real B-roll for Dr. Byte: one real clip per spoken line (Pixabay 4K, Wikimedia Commons), cut to the voice.

    # 1. plan: split the voiceover into shots (one per sentence / ~2-4 s) and guess a search query per shot
    python scripts/broll.py plan videos/<slug>/words.json --after 3.0 --out videos/<slug>/broll.json
    #    -> the prompt-architect edits the "query" of each shot (concrete, visual, English, 2-4 words)
    # 2. fetch + build: download the best clip per shot (4K first), cut it to the shot, 1080x1920, one track
    python scripts/broll.py build videos/<slug>/broll.json --out videos/<slug>/broll.mp4

- Sources, in order per shot (a shot can set "sources" to change it):
  * Pixabay videos (free key, up to 4K) - everyday scenes, objects, places. Pixabay Content License:
    free commercial use, no attribution needed (we still credit "B-roll: Pixabay").
  * Pixabay photos - when no video fits; turned into a slow Ken Burns move.
  * Wikimedia Commons (no key) - historical photos and footage for The Dr. Byte Files (Ponzi, 1920s
    newspapers...). Only public-domain / CC0 / CC BY / CC BY-SA files are taken; author and licence are
    stored per shot and MUST be credited in the description (the build prints the credit lines).
  * Pexels videos - only if a key exists (PEXELS_API_KEY, or PEXELS_VIA_PROXY=1 with a network secret).
- Keys are never committed: PIXABAY_API_KEY is read from the environment or from the gitignored `.env`
  at the repo root.
- Quality: prefers 4K (3840/2160) sources, then the largest >= 1080 px. Landscape 4K is centre-cropped to
  9:16 (2160 px tall -> sharp 1080x1920). The same stock video is never used twice in one Short.
- People in stock clips are real people: never caption them as the scammer, the victim or the "patient".
  Use objects, hands, screens, places for scam topics (the query rules in the prompt-architect say so).
- No paid API. If no key is set or nothing is found for a shot, that shot is marked "code" and the caller
  keeps the code animation for it.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.error
import urllib.request
from pathlib import Path

PEXELS_URL = "https://api.pexels.com/videos/search"
PIXABAY_URL = "https://pixabay.com/api/videos/"
PIXABAY_PHOTOS_URL = "https://pixabay.com/api/"
COMMONS_URL = "https://commons.wikimedia.org/w/api.php"
PLACEHOLDER = "pexels_placeholder_replaced_by_proxy"
OK_LICENCES = ("public domain", "pd", "cc0", "cc by", "cc-by")
ROOT = Path(__file__).resolve().parent.parent


def load_env(path: Path = ROOT / ".env") -> None:
    """Read KEY=value lines from the gitignored .env into os.environ (existing variables win)."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
UA = "dr-byte-studio/1.0"
STOP = set("""a an the and or but if then so to of in on at for with from by as is are was were be been being am
i you he she it we they me him her them my your his its our their this that these those there here what which who
whom whose when where why how not no yes do does did done have has had just only very really too also again
all any some more most much many can could will would should may might must shall let lets get got gets
it's that's you're i'm don't doesn't didn't can't won't isn't aren't wasn't weren't i've you've we're they're
one two three four five now still even ever never always every each into out up down over under about after
before because while until than like want wants need needs know knows think thinks say says said tell told
go goes going went come comes came make makes made take takes took see sees saw look looks thing things way
dr byte doctor diagnosis fifty euros session file case symptom running""".split())


# ---------- planning ----------
def shots_from_words(words: list[dict], after: float = 0.0, min_len: float = 1.6, max_len: float = 4.0) -> list[dict]:
    """Split the voiceover into shots: break on sentence ends, or when a shot reaches max_len seconds.
    Words before `after` (the hook, made by AI or code) are skipped. Short leftovers join the previous shot."""
    shots: list[dict] = []
    cur: list[dict] = []
    for i, w in enumerate(words):
        if w["end"] <= after:
            continue
        cur.append(w)
        dur = cur[-1]["end"] - cur[0]["start"]
        end_sentence = bool(re.search(r"[.!?]$", w["word"]))
        last = i == len(words) - 1
        if (end_sentence and dur >= min_len) or dur >= max_len or last:
            shots.append({"start": round(max(cur[0]["start"], after), 3), "end": round(cur[-1]["end"], 3),
                          "text": " ".join(x["word"] for x in cur)})
            cur = []
    merged: list[dict] = []
    for s in shots:
        if merged and s["end"] - s["start"] < min_len:
            merged[-1]["end"] = s["end"]
            merged[-1]["text"] += " " + s["text"]
        else:
            merged.append(s)
    for a, b in zip(merged, merged[1:]):  # no gaps between shots: each lasts until the next starts
        a["end"] = b["start"]
    return merged


def guess_query(text: str, n: int = 3) -> str:
    words = [re.sub(r"[^a-z0-9']", "", t.lower()) for t in text.split()]
    keep = [w for w in words if len(w) > 2 and w not in STOP and not w.isdigit()]
    seen: list[str] = []
    for w in sorted(keep, key=len, reverse=True):
        if w not in seen:
            seen.append(w)
    return " ".join(seen[:n]) or "city night"


# ---------- search ----------
def _get_json(url: str, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def search_pexels(query: str, per_page: int = 15) -> list[dict]:
    key = os.environ.get("PEXELS_API_KEY") or (PLACEHOLDER if os.environ.get("PEXELS_VIA_PROXY") else None)
    if not key:
        return []
    url = PEXELS_URL + "?" + urllib.parse.urlencode({"query": query, "per_page": per_page, "size": "large"})
    data = _get_json(url, {"Authorization": key})
    out = []
    for v in data.get("videos", []):
        for f in v.get("video_files", []):
            if f.get("file_type") == "video/mp4" and f.get("width") and f.get("height"):
                out.append({"source": "pexels", "id": f"pexels-{v['id']}", "url": f["link"], "width": f["width"],
                            "height": f["height"], "duration": v.get("duration", 0), "page": v.get("url", ""),
                            "author": (v.get("user") or {}).get("name", ""), "tags": v.get("url", "")})
    return out


def search_pixabay(query: str, per_page: int = 15) -> list[dict]:
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    url = PIXABAY_URL + "?" + urllib.parse.urlencode({"key": key, "q": query, "per_page": per_page,
                                                      "safesearch": "true", "video_type": "film"})
    data = _get_json(url)
    out = []
    for v in data.get("hits", []):
        for size, f in (v.get("videos") or {}).items():
            if f.get("url") and f.get("width") and f.get("height"):
                out.append({"source": "pixabay", "id": f"pixabay-{v['id']}", "url": f["url"], "width": f["width"],
                            "height": f["height"], "duration": v.get("duration", 0), "page": v.get("pageURL", ""),
                            "author": v.get("user", ""), "tags": v.get("tags", "")})
    return out


def search_pixabay_photos(query: str, per_page: int = 15) -> list[dict]:
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    url = PIXABAY_PHOTOS_URL + "?" + urllib.parse.urlencode({"key": key, "q": query, "per_page": per_page,
                                                             "safesearch": "true", "image_type": "photo"})
    out = []
    for v in _get_json(url).get("hits", []):
        src = v.get("largeImageURL")
        if src:
            out.append({"source": "pixabay-photo", "kind": "photo", "id": f"pixabay-photo-{v['id']}", "url": src,
                        "width": v.get("imageWidth", 0), "height": v.get("imageHeight", 0), "duration": 0,
                        "page": v.get("pageURL", ""), "author": v.get("user", ""),
                        "tags": v.get("tags", "")})
    return out


def _licence_ok(name: str) -> bool:
    n = (name or "").lower()
    return any(n.startswith(x) or x in n for x in OK_LICENCES) and "nc" not in n.split() and "-nc" not in n


def search_commons(query: str, per_page: int = 10) -> list[dict]:
    """Wikimedia Commons files (videos and photos) with a free licence. The API asks for a descriptive
    User-Agent and few requests; it may answer 'too many requests' from shared cloud IPs - then skipped."""
    out = []
    for kind, ft in (("video", "filetype:video"), ("photo", "filetype:bitmap")):
        params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
                  "gsrsearch": f"{ft} {query}", "gsrlimit": per_page, "prop": "imageinfo",
                  "iiprop": "url|size|mime|extmetadata", "iiextmetadatafilter": "LicenseShortName|Artist"}
        data = _get_json(COMMONS_URL + "?" + urllib.parse.urlencode(params))
        for p in (data.get("query") or {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata") or {}
            lic = (meta.get("LicenseShortName") or {}).get("value", "")
            if not ii.get("url") or not _licence_ok(lic):
                continue
            author = re.sub(r"<[^>]+>", "", (meta.get("Artist") or {}).get("value", "")).strip()
            out.append({"source": "wikimedia", "kind": kind, "id": f"commons-{p.get('pageid')}", "url": ii["url"],
                        "width": ii.get("width", 0), "height": ii.get("height", 0),
                        "duration": ii.get("duration", 0) or 0, "page": ii.get("descriptionurl", ""),
                        "author": author[:120], "licence": lic, "tags": p.get("title", "")})
    return out


SEARCHERS = {"pixabay": search_pixabay, "pixabay-photo": search_pixabay_photos, "wikimedia": search_commons,
             "pexels": search_pexels}
DEFAULT_ORDER = ["pixabay", "pexels", "pixabay-photo", "wikimedia"]


def score(c: dict, need: float) -> float:
    """Higher is better: long enough, sharp after a 9:16 crop, 4K first, portrait a small bonus.
    Files far above 4K are not preferred (download size)."""
    if c.get("kind") != "photo" and c["duration"] and c["duration"] < need:
        return -1.0
    w, h = c["width"], c["height"]
    crop_h = h if w / h >= 9 / 16 else w * 16 / 9  # height of the 9:16 area we can keep
    s = min(crop_h, 2160) / 1920
    if max(w, h) >= 3840:
        s += 0.5
    if h > w:
        s += 0.2
    if c.get("kind") == "photo":
        s -= 0.4  # real motion beats a still
    if max(w, h) > 4096:
        s -= 0.3
    return s


def relevance(c: dict, query: str) -> float:
    """Share of the query's content words found in the clip's tags/title/page (0..1)."""
    words = [w for w in re.findall(r"[a-z]+", query.lower()) if w not in STOP and len(w) > 2]
    if not words:
        return 1.0
    hay = re.sub(r"[^a-z]+", " ", str(c.get("tags", "")).lower())
    return sum(1 for w in words if re.search(rf"\b{w}", hay)) / len(words)


def pick(cands: list[dict], need: float, used: set[str], query: str = "", min_rel: float = 0.5) -> dict | None:
    """Best usable clip whose tags match at least half of the query words; None if nothing matches
    (better a code-animated shot than an unrelated one)."""
    ok = [c for c in cands if c["id"] not in used and min(c["width"], c["height"]) >= 1080 and score(c, need) > 0
          and relevance(c, query) >= min_rel]
    return max(ok, key=lambda c: (relevance(c, query), score(c, need))) if ok else None


# ---------- build ----------
def download(url: str, dest: Path) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    import shutil
    import time
    if shutil.which("curl") and "pixabay.com" in url:   # the Pixabay CDN refuses Python's HTTP client; curl with our honest UA works
        for attempt in range(4):
            r = subprocess.run(["curl", "-sSL", "--fail", "-A", UA, "--max-time", "300", "-o", str(dest), url], capture_output=True)
            if r.returncode == 0 and dest.exists() and dest.stat().st_size > 0:
                return dest
            time.sleep(6 * (attempt + 1))
        dest.unlink(missing_ok=True)
        raise RuntimeError(f"download failed: {url}")
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            return dest
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 503) or attempt == 3:
                raise
            time.sleep(8 * (attempt + 1))
    return dest


def cut(src: Path, out: Path, seconds: float, w: int = 1080, h: int = 1920, offset: float = 0.0) -> None:
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,fps=30,"
          f"format=yuv420p")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{offset:.2f}", "-i", str(src), "-t",
                    f"{seconds:.3f}", "-vf", vf, "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                    str(out)], check=True)


def photo_clip(src: Path, out: Path, seconds: float, w: int = 1080, h: int = 1920) -> None:
    """Still photo -> slow push-in (Ken Burns), 30 fps."""
    frames = max(1, round(seconds * 30))
    vf = (f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,crop={w * 2}:{h * 2},"
          f"zoompan=z='min(zoom+0.0008,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps=30,"
          f"setsar=1,format=yuv420p")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf", vf, "-frames:v", str(frames),
                    "-c:v", "libx264", "-crf", "18", str(out)], check=True)


def credits(plan: dict) -> list[str]:
    """Credit lines for the description. Wikimedia (CC BY / BY-SA) needs author + licence; Pixabay/Pexels optional."""
    lines, stock = [], set()
    for s in plan["shots"]:
        if s.get("source") == "wikimedia":
            lines.append(f"{s.get('author') or 'Unknown author'}, {s.get('licence')}, via Wikimedia Commons: {s.get('page')}")
        elif s.get("source") in ("pixabay", "pixabay-photo", "pexels"):
            stock.add("Pexels" if s["source"] == "pexels" else "Pixabay")
    if stock:
        lines.append("B-roll: " + " / ".join(sorted(stock)))
    return lines


def concat(parts: list[Path], out: Path) -> None:
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(out)], check=True)
    lst.unlink()


def build(plan_path: Path, out: Path, cache: Path, size: tuple[int, int] = (1080, 1920)) -> dict:
    """size = (1080, 1920) for Shorts, (1920, 1080) for long videos."""
    plan = json.loads(plan_path.read_text())
    cache.mkdir(parents=True, exist_ok=True)
    parts_dir = out.parent / "broll-parts"
    parts_dir.mkdir(parents=True, exist_ok=True)
    used: set[str] = set()
    parts: list[Path] = []
    for i, shot in enumerate(plan["shots"]):
        need = shot["end"] - shot["start"]
        if shot.get("source") == "code":
            continue
        c = None
        for name in shot.get("sources") or DEFAULT_ORDER:
            try:
                c = pick(SEARCHERS[name](shot["query"]), need, used, shot["query"])
            except Exception as exc:  # no key, rate limit, network
                shot.setdefault("errors", []).append(f"{name}: {exc}"[:200])
            if c:
                break
        if not c:
            shot["source"] = "code"
            continue
        used.add(c["id"])
        ext = Path(urllib.parse.urlparse(c["url"]).path).suffix or ".mp4"
        part = parts_dir / f"shot-{i:02d}.mp4"
        try:
            raw = download(c["url"], cache / f"{c['id']}-{c['width']}x{c['height']}{ext}")
            if c.get("kind") == "photo":
                photo_clip(raw, part, need, *size)
            else:
                offset = 0.5 if c["duration"] and c["duration"] > need + 1.0 else 0.0  # skip a shaky first frame
                cut(raw, part, need, *size, offset=offset)
        except Exception as exc:  # download refused / rate limit / broken file: keep code animation
            shot.setdefault("errors", []).append(f"download {c['source']}: {exc}"[:200])
            shot["source"] = "code"
            continue
        shot.update({"source": c["source"], "clip": str(part), "page": c["page"], "author": c["author"],
                     "licence": c.get("licence", "Pixabay Content License" if "pixabay" in c["source"] else ""),
                     "resolution": f"{c['width']}x{c['height']}"})
        parts.append(part)
    plan_path.write_text(json.dumps(plan, indent=1))
    if parts and all(s.get("source") != "code" for s in plan["shots"]):
        concat(parts, out)
        print(f"b-roll track: {out}")
    missing = [i for i, s in enumerate(plan["shots"]) if s.get("source") == "code"]
    print(f"shots: {len(plan['shots'])}, stock: {len(parts)}, code fallback: {missing or 'none'}")
    for line in credits(plan):
        print("CREDIT:", line)
    return plan


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="words.json -> broll.json (shots + guessed queries)")
    p.add_argument("words")
    p.add_argument("--after", type=float, default=0.0, help="seconds covered by the AI/code hook")
    p.add_argument("--max-len", type=float, default=4.0)
    p.add_argument("--out", required=True)
    b = sub.add_parser("build", help="broll.json -> per-shot clips (+ one track when every shot has stock)")
    b.add_argument("plan")
    b.add_argument("--out", required=True)
    b.add_argument("--cache", default=str(Path.home() / ".cache" / "dr-byte-broll"))
    b.add_argument("--size", default="1080x1920", help="1080x1920 (Shorts) or 1920x1080 (long videos)")
    a = ap.parse_args()
    load_env()
    if a.cmd == "plan":
        words = json.loads(Path(a.words).read_text())
        shots = shots_from_words(words, after=a.after, max_len=a.max_len)
        for s in shots:
            s["query"] = guess_query(s["text"])
        Path(a.out).write_text(json.dumps({"after": a.after, "shots": shots}, indent=1))
        print(f"{len(shots)} shots -> {a.out} (edit the queries, then run build)")
    else:
        try:
            build(Path(a.plan), Path(a.out), Path(a.cache), tuple(int(x) for x in a.size.lower().split("x")))
        except Exception as exc:
            print(f"FAILED: {exc}")
            sys.exit(1)


if __name__ == "__main__":
    main()
