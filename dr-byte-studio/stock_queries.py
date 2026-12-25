#!/usr/bin/env python3
"""Adds stock-footage search queries ("queries": 3 alternatives per beat) to a brief file, using Claude haiku (headless).

python3 dr-byte-studio/stock_queries.py briefs/brief_01.json [more files]
Pixabay's search matches tags, so queries are 1-3 common, concrete English words (an object, a place, a screen), never people.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROMPT = """For each beat of each Short below, give 3 alternative STOCK FOOTAGE search queries for Pixabay (video search matches tags).
Rules: each query is 1-3 very common English words naming ONE concrete thing that exists as a stock clip, e.g. "padlock", "router",
"smartphone night", "usb cable", "keyboard typing", "red light", "server room", "street night", "toggle switch", "city lights".
Order: best match first, then safer and more generic alternatives. NEVER people, faces, hands, crowds, doctors or labs with people.
The beat's meaning matters more than the spoken words: show the OBJECT or PLACE the line is about, or a fitting mood shot (dark corridor, rain on window).
Reply with ONLY JSON: {{"concepts":[{{"slug":"...","beats":[["q1","q2","q3"], ... 12 lists ...]}}]}}

{data}"""


def main(files: list[str]) -> int:
    rc = 0
    for f in files:
        p = Path(f)
        b = json.loads(p.read_text(encoding="utf-8"))
        data = [{"slug": c["slug"], "title": c["title"], "beats": [x["line"] for x in c["beats"]]} for c in b["concepts"]]
        for attempt in (1, 2, 3):
            r = subprocess.run(["claude", "-p", PROMPT.format(data=json.dumps(data, ensure_ascii=False)), "--model", "haiku"],
                               capture_output=True, text=True, timeout=600)
            txt = r.stdout[r.stdout.find("{"): r.stdout.rfind("}") + 1]
            try:
                res = json.loads(txt)
                m = {c["slug"]: c["beats"] for c in res["concepts"]}
                ok = all(len(m.get(c["slug"], [])) == len(c["beats"]) and all(isinstance(q, list) and q for q in m[c["slug"]])
                         for c in b["concepts"])
            except Exception:
                ok = False
            if ok:
                for c in b["concepts"]:
                    for beat, qs in zip(c["beats"], m[c["slug"]]):
                        beat["queries"] = [str(q).strip().lower() for q in qs][:3]
                p.write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")
                print(f"{f}: queries added")
                break
            print(f"{f}: attempt {attempt} failed")
        else:
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
