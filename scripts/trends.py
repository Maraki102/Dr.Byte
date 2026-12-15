"""Collect free trend signals for a topic: Google Trends daily searches + Reddit top posts.

    python scripts/trends.py "gaming couples" --geo US --subs gaming relationships

Writes trends/<date>-<slug>.json. A source that cannot be reached is recorded as an error,
never invented. YouTube outliers come from the vidIQ / Composio tools inside /autopilot.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ytlib import ROOT, slugify  # noqa: E402

UA = {"User-Agent": "dr-byte-trends/1.0"}


def google_trends(geo: str) -> list[dict]:
    import requests

    resp = requests.get(f"https://trends.google.com/trending/rss?geo={geo}", headers=UA, timeout=30)
    resp.raise_for_status()
    ns = {"ht": "https://trends.google.com/trending/rss"}
    items = []
    for item in ET.fromstring(resp.content).iter("item"):
        items.append({
            "title": item.findtext("title"),
            "traffic": item.findtext("ht:approx_traffic", namespaces=ns),
            "news": [n.findtext("ht:news_item_title", namespaces=ns) for n in item.findall("ht:news_item", ns)][:2],
        })
    return items


def reddit_top(sub: str, query: str | None) -> list[dict]:
    import requests

    if query:
        url = f"https://www.reddit.com/r/{sub}/search.json?q={query}&restrict_sr=1&sort=top&t=week&limit=10"
    else:
        url = f"https://www.reddit.com/r/{sub}/top.json?t=day&limit=10"
    resp = requests.get(url, headers=UA, timeout=30)
    resp.raise_for_status()
    return [{"title": p["data"]["title"], "score": p["data"]["score"], "comments": p["data"]["num_comments"],
             "url": "https://www.reddit.com" + p["data"]["permalink"]}
            for p in resp.json()["data"]["children"]]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("topic")
    ap.add_argument("--geo", default="US")
    ap.add_argument("--subs", nargs="*", default=["popular"])
    args = ap.parse_args()

    report: dict = {"topic": args.topic, "date": dt.date.today().isoformat(), "sources": {}}
    try:
        report["sources"]["google_trends"] = google_trends(args.geo)
    except Exception as exc:
        report["sources"]["google_trends"] = {"error": str(exc)}
    for sub in args.subs:
        try:
            report["sources"][f"reddit/{sub}"] = reddit_top(sub, args.topic if sub != "popular" else None)
        except Exception as exc:
            report["sources"][f"reddit/{sub}"] = {"error": str(exc)}

    out = ROOT / "trends" / f"{report['date']}-{slugify(args.topic)}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = [k for k, v in report["sources"].items() if not isinstance(v, dict)]
    print(f"trends: {out}  sources ok: {ok or 'none'}")


if __name__ == "__main__":
    main()
