#!/usr/bin/env python3
"""Adds "tag" and "head" to every beat of a brief for the typographic card style (Anton, big yellow headline on a navy card).
python3 dr-byte-studio/card_text.py briefs/brief_01.json [more]        (uses headless `claude -p --model haiku`)
tag  = ONE word, the topic label on the yellow sticker (PRIVACY, ANDROID, IPHONE, ADS, WIFI ...)
head = 2-5 words, UPPERCASE, the punchy keyword version of the spoken line, '|' marks the line break, '>' allowed."""
import json, re, subprocess, sys
from pathlib import Path

ASK = """For each spoken line of a Short, write the TEXT CARD that is shown big on screen while it is spoken.
tag: ONE word in capitals, the topic label (e.g. PRIVACY, ANDROID, IPHONE, ADS, WIFI, BATTERY, LOCATION, APPS, ACCOUNT, TV).
head: 2-5 words in capitals, the punchy keyword version of the line (not the whole sentence), '|' marks a line break so every
line has at most 14 characters; the symbol '>' is allowed; no digits, no emoji, no quotes. The first card is the HOOK and must hit
hard. Keep the same facts. Return ONLY a JSON array of {n} objects {{"tag":"...","head":"..."}}, one per line, in order.
Lines:
{lines}"""

def one(beats):
    for _ in range(4):
        r = subprocess.run(["claude", "-p", "--model", "haiku", "--no-session-persistence"],
                           input=ASK.format(n=len(beats), lines="\n".join(f"{i+1}. {b['line']}" for i, b in enumerate(beats))),
                           capture_output=True, text=True, timeout=300)
        m = re.search(r"\[.*\]", r.stdout, re.S)
        try:
            arr = json.loads(m.group(0))
            ok = len(arr) == len(beats) and all(re.fullmatch(r"[A-Z0-9 ]{2,12}", x["tag"]) and 3 <= len(x["head"]) <= 44
                                               and all(len(p) <= 15 for p in x["head"].split("|")) and not re.search(r"\d", x["head"])
                                               for x in arr)
            if ok:
                return arr
        except Exception:
            pass
    return None

for f in sys.argv[1:]:
    p = Path(f); b = json.loads(p.read_text(encoding="utf-8"))
    bad = 0
    for c in b["concepts"]:
        arr = one(c["beats"])
        if not arr:
            bad += 1; print("FAILED", c["slug"]); continue
        for x, t in zip(c["beats"], arr):
            x["tag"], x["head"] = t["tag"].strip(), t["head"].strip().upper()
    p.write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f, "cards added" if not bad else f"{bad} concepts without cards")
