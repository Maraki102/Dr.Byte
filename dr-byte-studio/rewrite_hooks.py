#!/usr/bin/env python3
"""Rewrites the spoken lines of prepared briefs with the strong-hook / turn-every-3-seconds rules, then validates.
python3 dr-byte-studio/rewrite_hooks.py briefs/brief_01.json [more]   (keeps titles, slugs, visuals; run stock_queries.py afterwards)"""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import viral_spy as v

ASK = """Rewrite the 12 spoken lines of this Dr. Byte YouTube Short so it grips from the first second. Same topic, same true facts, same deadpan voice.
RULES: line 1 = the HOOK, at most 7 words: a shocking claim, forbidden-sounding fact, accusation at the viewer or impossible-sounding
contradiction - no greeting, no definition, no mild question; it opens a loop that only line 12 closes. Lines 3, 5, 7, 9, 11 are each a TURN
(reversal, escalation, new reveal: "But...", "Worse:", "Except it wasn't..."); line 9 is the biggest twist. Every line adds a NEW fact,
no filler. 12 lines, each 5-6 words (whole script 62-72 words), NO digits, no invented numbers or studies, end with one practical
protective step, and line 12 flows straight back into line 1 so the Short loops. Keep the title's question answered at the end.
Title: {title}
Current lines:
{lines}
Reply with ONLY a JSON array of 12 strings."""

def main(files):
    for f in files:
        p = Path(f); b = json.loads(p.read_text(encoding="utf-8"))
        for c in b["concepts"]:
            for attempt in range(4):
                r = subprocess.run(["claude", "-p", "--model", "sonnet", "--no-session-persistence"],
                                   input=ASK.format(title=c["title"], lines="\n".join(f"{i+1}. {x['line']}" for i, x in enumerate(c["beats"]))),
                                   capture_output=True, text=True, timeout=600)
                m = re.search(r"\[.*\]", r.stdout, re.S)
                try:
                    new = json.loads(m.group(0)); words = sum(len(x.split()) for x in new)
                    ok = len(new) == 12 and 60 <= words <= 76 and len(new[0].split()) <= 8 and not any(re.search(r"\d", x) for x in new)
                except Exception:
                    ok = False
                if ok:
                    for x, t in zip(c["beats"], new): x["line"] = t.strip()
                    print(c["slug"], "|", new[0]); break
            else:
                print("FAILED", c["slug"])
        p.write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f, v.validate(b) or "valid")

main(sys.argv[1:])
