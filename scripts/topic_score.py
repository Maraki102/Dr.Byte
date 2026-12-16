"""Score Dr. Byte video ideas on 5 criteria and keep only ideas above 8/10.

    total = (2*Search Demand + 2*Trend Velocity + Competition + Production Feasibility + CPM Value) / 7

Every criterion is 0-10 and measured with free tools:
- Search Demand: median views of the top YouTube search results for the idea's search phrase (yt-dlp, no login).
- Trend Velocity: 80th-percentile views of videos uploaded THIS MONTH for the same phrase (fresh demand).
- Competition (inverted, 10 = open field): share of verified channels and of 100k+ videos in the top results;
  unverified channels with 100k+ views ("small channels winning") lift the score.
- Production Feasibility: rubric for our free pipeline (faces, brand footage, paid tools, stock B-roll hits).
- CPM Value: advertiser tier of the topic (finance/security highest). A tier, not a real CPM figure.

Usage:
    python3 scripts/topic_score.py score --idea "Why scam texts know your name" --query "scam text message"
    python3 scripts/topic_score.py batch ideas.json --out trends/2026-12-16-topic-scores
ideas.json = [{"idea", "query", "category"?, "needs_faces"?, "needs_brand_footage"?, "needs_paid"?, "comment_gap"?}]
Writes <out>.json and <out>.md; only rows with "pass": true may go to the scriptwriter.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import ROOT  # noqa: E402

WEIGHTS = {"search_demand": 2, "trend_velocity": 2, "competition": 1, "feasibility": 1, "cpm_value": 1}
THRESHOLD = 8.0  # an idea must score MORE than this
# log10 view ranges mapped to 0-10 (tune here after /review, never per idea)
DEMAND_RANGE = (2.0, 5.7)    # median 100 views -> 0, ~500k -> 10
VELOCITY_RANGE = (2.0, 5.0)  # p80 of this month's uploads: 100 -> 0, 100k -> 10
BIG = 100_000
MONTH_FILTER = "EgIIBA%3D%3D"  # YouTube search filter "upload date: this month"

CPM_TIERS = [  # (score, words) - first match wins, highest tier first
    (10, "bank banking credit card loan mortgage invest investing investment stock stocks crypto bitcoin "
         "tax taxes insurance money debt savings retirement finance financial wallet payment paypal"),
    (9, "scam scams scammer fraud phishing smishing hack hacked hacker password passwords security "
        "privacy vpn identity theft antivirus malware 2fa breach"),
    (8, "software app apps subscription subscriptions phone smartphone iphone android laptop computer "
        "ai chatgpt cloud tech gadget"),
    (7, "productivity habit habits focus career job business marketing online shopping"),
    (5, "health sleep fitness diet lifestyle relationship dating travel"),
    (3, "gaming game games meme memes prank funny cat cats dog dogs music movie celebrity"),
]
CATEGORY_CPM = {"finance": 10, "security": 9, "tech": 8, "productivity": 7, "lifestyle": 5, "entertainment": 3}


def _scale(value: float, lo: float, hi: float) -> float:
    return round(max(0.0, min(10.0, (value - lo) / (hi - lo) * 10)), 1)


def _median(values: list[float]) -> float:
    v = sorted(values)
    if not v:
        return 0
    mid = len(v) // 2
    return v[mid] if len(v) % 2 else (v[mid - 1] + v[mid]) / 2


def _percentile(values: list[float], p: float) -> float:
    v = sorted(values)
    if not v:
        return 0
    return v[min(len(v) - 1, int(round(p * (len(v) - 1))))]


def demand_score(views: list[int]) -> float:
    med = _median(views)
    return _scale(math.log10(med), *DEMAND_RANGE) if med > 0 else 0


def velocity_score(month_views: list[int]) -> float:
    p80 = _percentile(month_views, 0.8)
    return _scale(math.log10(p80), *VELOCITY_RANGE) if p80 > 0 else 0


def competition_score(entries: list[dict]) -> float:
    rows = [e for e in entries if e.get("view_count") is not None]
    if not rows:
        return 5.0
    n = len(rows)
    verified = sum(1 for e in rows if e.get("channel_is_verified")) / n
    big = sum(1 for e in rows if e["view_count"] >= BIG) / n
    small_winners = sum(1 for e in rows if e["view_count"] >= BIG and not e.get("channel_is_verified"))
    score = 10 * (1 - 0.6 * verified - 0.4 * big) + 2 * min(1.0, small_winners / 3)
    return round(max(0.0, min(10.0, score)), 1)


def feasibility_score(needs_faces: bool = False, needs_brand_footage: bool = False,
                      needs_paid: bool = False, stock_hits: int | None = None) -> float:
    score = 10
    score -= 3 if needs_faces else 0          # real people on camera: we have only Dr. Byte + stock
    score -= 3 if needs_brand_footage else 0  # logos/brand clips we have no rights to
    score -= 3 if needs_paid else 0           # needs a paid generator or API
    if stock_hits is not None and stock_hits < 20:
        score -= 2                            # too little free 4K B-roll for the topic
    return max(0, score)


def cpm_score(text: str, category: str | None = None) -> float:
    if category:
        return CATEGORY_CPM.get(category.lower(), 5)
    words = set(text.lower().replace("-", " ").split())
    for score, tier in CPM_TIERS:
        if words & set(tier.split()):
            return score
    return 5


def total(scores: dict) -> float:
    return round(sum(scores[k] * w for k, w in WEIGHTS.items()) / sum(WEIGHTS.values()), 2)


def passes(value: float) -> bool:
    return value > THRESHOLD


def score_row(idea: str, query: str, scores: dict, evidence: dict | None = None,
              comment_gap: str | None = None) -> dict:
    t = total(scores)
    return {"idea": idea, "query": query, "scores": scores, "total": t, "pass": passes(t),
            "comment_gap": comment_gap, "evidence": evidence or {}}


def report_md(rows: list[dict]) -> str:
    rows = sorted(rows, key=lambda r: r["total"], reverse=True)
    out = ["# Topic scores", "",
           f"Formula: (2*Demand + 2*Velocity + Competition + Feasibility + CPM) / 7. Kept only if > {THRESHOLD}.",
           "Demand/Velocity/Competition measured from YouTube search (yt-dlp); CPM is an advertiser tier, "
           "not a real CPM figure.", "",
           "| Verdict | Total | Demand x2 | Velocity x2 | Competition | Feasibility | CPM | Idea | Search phrase |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        s = r["scores"]
        out.append(f"| {'PASS' if r['pass'] else 'DROP'} | {r['total']} | {s['search_demand']} | "
                   f"{s['trend_velocity']} | {s['competition']} | {s['feasibility']} | {s['cpm_value']} | "
                   f"{r['idea']} | {r['query']} |")
    gaps = [r for r in rows if r.get("comment_gap")]
    if gaps:
        out += ["", "## Comment gaps behind the ideas", ""]
        out += [f"- {r['idea']}: {r['comment_gap']}" for r in gaps]
    return "\n".join(out) + "\n"


# ---------- measuring (network) ----------

def search_entries(query: str, extra: str = "", limit: int = 30) -> list[dict]:
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
    if extra:
        url += "&sp=" + extra
    try:
        out = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", str(limit), "-J", url],
                             capture_output=True, text=True, timeout=150)
        data = json.loads(out.stdout or "{}")
    except (subprocess.TimeoutExpired, json.JSONDecodeError):
        return []
    return [e for e in data.get("entries") or [] if e.get("view_count") is not None][:limit]


def stock_hits(query: str) -> int | None:
    try:
        from broll import load_env
        load_env()
    except Exception:  # noqa: BLE001
        pass
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    words = " ".join(query.split()[:2])
    url = f"https://pixabay.com/api/videos/?key={key}&q={urllib.parse.quote_plus(words)}&per_page=3"  # per_page minimum is 3
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "dr-byte-topic-score/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return int(json.load(r).get("totalHits", 0))
    except Exception:  # noqa: BLE001
        return None


def measure(item: dict) -> dict:
    query = item["query"]
    rel = search_entries(query)
    month = search_entries(query, MONTH_FILTER, limit=40)
    hits = stock_hits(query)
    scores = {
        "search_demand": demand_score([e["view_count"] for e in rel]),
        "trend_velocity": velocity_score([e["view_count"] for e in month]),
        "competition": competition_score(rel),
        "feasibility": feasibility_score(item.get("needs_faces", False), item.get("needs_brand_footage", False),
                                         item.get("needs_paid", False), hits),
        "cpm_value": cpm_score(item["idea"] + " " + query, item.get("category")),
    }
    evidence = {
        "results": len(rel), "median_views": _median([e["view_count"] for e in rel]),
        "month_results": len(month), "month_p80_views": _percentile([e["view_count"] for e in month], 0.8),
        "verified_share": round(sum(1 for e in rel if e.get("channel_is_verified")) / len(rel), 2) if rel else None,
        "stock_hits": hits,
        "top": [{"id": e.get("id"), "title": e.get("title"), "channel": e.get("channel"),
                 "views": e.get("view_count")} for e in sorted(rel, key=lambda e: -e["view_count"])[:5]],
        "gaps": [] if rel and month else ["search failed or empty: score is not reliable"],
    }
    return score_row(item["idea"], query, scores, evidence, item.get("comment_gap"))


def write(rows: list[dict], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    out.with_suffix(".md").write_text(report_md(rows), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    one = sub.add_parser("score")
    one.add_argument("--idea", required=True)
    one.add_argument("--query", required=True, help="the phrase a viewer would type into YouTube")
    one.add_argument("--category", choices=sorted(CATEGORY_CPM))
    for flag in ("needs-faces", "needs-brand-footage", "needs-paid"):
        one.add_argument("--" + flag, action="store_true")
    one.add_argument("--comment-gap")
    one.add_argument("--out")
    many = sub.add_parser("batch")
    many.add_argument("ideas")
    many.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "score":
        items = [{"idea": a.idea, "query": a.query, "category": a.category, "needs_faces": a.needs_faces,
                  "needs_brand_footage": a.needs_brand_footage, "needs_paid": a.needs_paid,
                  "comment_gap": a.comment_gap}]
    else:
        items = json.loads(Path(a.ideas).read_text(encoding="utf-8"))
    rows = [measure(i) for i in items]
    out = Path(a.out) if a.out else ROOT / "trends" / f"{date.today()}-topic-scores"
    write(rows, out)
    for r in sorted(rows, key=lambda r: -r["total"]):
        print(f"{'PASS' if r['pass'] else 'DROP'} {r['total']:>5}  {r['idea']}  {r['scores']}")
    print(f"-> {out.with_suffix('.md')}")


if __name__ == "__main__":
    main()
