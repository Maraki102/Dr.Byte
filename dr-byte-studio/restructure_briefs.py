#!/usr/bin/env python3
"""Rewrites prepared briefs (12 beats) into the locked 9-beat Viral Template (viral_template.py): shock hook, a micro-twist every
3 seconds, seamless loop, <=52-character question title, plus card text (tag/head) and stock queries. Same topic and true facts.
    python3 dr-byte-studio/restructure_briefs.py briefs/brief_01.json [more]      (needs the local `claude` CLI, sonnet)"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import viral_template as vt
import viral_spy as v

ASK = """Rewrite this Dr. Byte YouTube Short into the LOCKED VIRAL TEMPLATE. Same topic, same TRUE facts, same deadpan voice, same slug.

TEMPLATE (code-checked)
- 9 beats = 9 blocks of about 3.0 s; every beat ONE spoken line of 6-9 words; whole script 54-78 words; NO digits, no invented numbers.
- Beat 1 = SHOCK HOOK, at most 8 words, shocking claim / accusation at the viewer / impossible-sounding contradiction. No greeting.
  Its visual is an EXTREME CLOSE-UP of shocking visual proof (never a face).
- Every beat brings a NEW reveal or reversal ("But...", "Worse:", "Except..."); beat 6 is the biggest twist; the last beats give one
  practical protective step. The title's question is answered by watching to the end.
- SEAMLESS LOOP: the last line has NO full stop and ends on a dash "—" mid-sentence; the first line starts with "—" + a lowercase word and
  completes that sentence. Example: last "...and the only reason they hid it was because—" / first "—this one setting can empty your account."
  Both sentences must read naturally (end of Short -> start of Short -> keeps going).
- dr_byte true ONLY in beats 2, 4, 6, 8 (visual = empty dark laboratory, no person); beats 1, 3, 5, 7, 9 are proof shots (one object, named light source, high contrast).
- Never "subscribe", "follow", "thanks for watching". No text/letters in pictures. Banned words: vibrant, 4k, masterpiece, ultra detailed.
- title: ONE curiosity question ending with "?", AT MOST 52 characters.
- each beat: "tag" (ONE uppercase word), "head" (2-5 uppercase words, "|" line break, at most 15 characters per line),
  "queries" (3 stock-footage phrases: concrete object + mood, no people).

Current concept (topic reference):
title: {title}
lines: {lines}

Reply with ONLY one JSON object: {{"slug":"{slug}","title":"...","pattern":"...","inspired_by_pattern_of":"...","beats":[{{"line":"","visual":"","dr_byte":false,"tag":"","head":"","queries":["","",""]}} x9]}}"""

def one(c):
    last = ""
    for attempt in range(5):
        p = ASK.format(title=c["title"], slug=c["slug"], lines=" / ".join(b["line"] for b in c["beats"]))
        if last:
            p += "\n\nYour previous answer failed these checks - fix every one:\n" + last
        r = subprocess.run(["claude", "-p", "--model", "sonnet", "--no-session-persistence"], input=p, capture_output=True, text=True, timeout=900)
        try:
            new = v.parse_json(r.stdout)
            new["slug"] = c["slug"]
            errs = vt.check_concept(new)
            for b in new["beats"]:
                if any(w in b.get("visual", "").lower() for w in v.BANNED):
                    errs.append("banned word in a visual")
                if any(len(x) > 15 for x in b.get("head", "").split("|")):
                    errs.append("head line longer than 15 characters")
            if not errs:
                return new
            last = "\n".join(errs)
        except Exception as exc:
            last = f"invalid JSON ({exc})"
    print("FAILED", c["slug"], last, flush=True)
    return None

def main(files):
    for f in files:
        p = Path(f); b = json.loads(p.read_text(encoding="utf-8"))
        with ThreadPoolExecutor(max_workers=5) as pool:
            new = list(pool.map(one, b["concepts"]))
        if all(new):
            b["concepts"] = new
            p.write_text(json.dumps(b, indent=1, ensure_ascii=False), encoding="utf-8")
            print(f, "->", v.validate(b) or "valid", flush=True)
        else:
            print(f, "NOT written (a concept failed)", flush=True)

main(sys.argv[1:])
