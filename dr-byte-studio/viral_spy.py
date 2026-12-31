#!/usr/bin/env python3
"""Competitor Viral Analyzer (free, no API key): yt-dlp -> top viral topics -> Claude (haiku) -> 5 original concepts.

    python3 dr-byte-studio/viral_spy.py [--competitors competitors.txt] [--per-channel 30] [--top 15] [--no-claude]

Writes  dr-byte-studio/viral_topics.json  (the Top-15 list with channel, title, views, outlier score)
        dr-byte-studio/viral_brief.json   (5 brand-new concepts for Dr. Byte, read by shorts_factory.py)

How the data is read (honest notes):
  * `yt-dlp --flat-playlist --dump-json` on a channel's /shorts tab gives titles and ids but NO view counts.
    Views come from (a) a per-video lookup (works when YouTube does not ask for a login; set YTDLP_COOKIES, a Netscape
    cookies.txt text, to make it work from GitHub's servers) and (b) the channel's /videos tab, which does carry views.
  * Ranking = views divided by the channel's own median (outlier score), so a 10M-view documentary does not drown
    a 2M-view Short. Views are shown next to every title.
  * Only PATTERNS go to Claude (hook, trigger, curiosity gap). It must write original concepts: no copied titles or ideas.
Claude: `claude -p --model haiku` (Claude Code CLI; in GitHub Actions use the CLAUDE_CODE_OAUTH_TOKEN secret).
No Claude available -> the script stops with a clear message; it never ships made-up concepts.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import viral_template as vt  # noqa: E402  (the locked Viral Template)
UA_NOTE = "dr-byte-studio/1.0"


def yt(args: list[str], timeout: int = 150) -> list[dict]:
    cmd = ["yt-dlp", "--no-warnings", "--ignore-errors", "--socket-timeout", "20", "--retries", "2", *args]
    cookies = os.environ.get("YTDLP_COOKIES")
    tmp = None
    if cookies:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False)
        tmp.write(cookies)
        tmp.close()
        cmd += ["--cookies", tmp.name]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return []
    finally:
        if tmp:
            os.unlink(tmp.name)
    out = []
    for line in r.stdout.splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def read_channels(path: Path) -> list[str]:
    urls = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            urls.append(line)
    return urls


def base_of(url: str) -> str:
    return re.sub(r"/(shorts|videos|streams|featured)/?$", "", url.rstrip("/"))


def video_url(d: dict) -> str:
    return d.get("webpage_url") or d.get("url") or f"https://www.youtube.com/watch?v={d.get('id')}"


def scan_channel(url: str, n: int) -> dict:
    base = base_of(url)
    res = {"channel": base.rsplit("/", 1)[-1], "url": url, "items": [], "notes": []}
    shorts = yt(["--flat-playlist", "--dump-json", "--playlist-end", str(n), base + "/shorts"])
    if shorts:
        # try views per video; stop at the first login wall (so a blocked runner does not waste minutes)
        enriched = 0
        for d in shorts[:3]:
            if d.get("view_count") is None:
                full = yt(["--skip-download", "--dump-json", "--no-playlist", video_url(d)], timeout=40)
                if full:
                    d.update({k: full[0].get(k) for k in ("view_count", "duration", "title")})
                    enriched += 1
        if enriched:
            def lookup(d):
                if d.get("view_count") is None:
                    full = yt(["--skip-download", "--dump-json", "--no-playlist", video_url(d)], timeout=40)
                    if full:
                        d.update({k: full[0].get(k) for k in ("view_count", "duration", "title")})
            with ThreadPoolExecutor(max_workers=6) as pool:
                list(pool.map(lookup, shorts[3:]))
        else:
            res["notes"].append("Shorts listed without view counts (YouTube asks for a login); set YTDLP_COOKIES")
        for d in shorts:
            res["items"].append({"title": d.get("title"), "views": d.get("view_count"), "kind": "short", "url": video_url(d)})
    else:
        res["notes"].append("no Shorts tab")
    vids = yt(["--flat-playlist", "--dump-json", "--playlist-end", str(n), base + "/videos"])
    for d in vids:
        res["items"].append({"title": d.get("title"), "views": d.get("view_count"),
                             "kind": "short" if (d.get("duration") or 999) <= 60 else "long", "url": video_url(d)})
    if not res["items"]:
        res["notes"].append("channel not reachable - skipped")
    return res


def rank(results: list[dict], top: int) -> list[dict]:
    items = []
    for r in results:
        views = [i["views"] for i in r["items"] if i["views"]]
        if len(views) < 3:
            continue
        med = statistics.median(views) or 1
        for i in r["items"]:
            if i["views"] and i["title"]:
                items.append({**i, "channel": r["channel"], "channel_median": int(med), "outlier": round(i["views"] / med, 2)})
    seen, out = set(), []
    for i in sorted(items, key=lambda x: (x["outlier"], x["views"]), reverse=True):
        key = re.sub(r"\W+", " ", i["title"].lower()).strip()
        if key in seen:
            continue
        seen.add(key)
        out.append(i)
        if len(out) >= top:
            break
    return out


CANON = """Dr. Byte: deadpan roast "diagnosis" persona of an English Shorts channel about scams, phones, apps and online habits.
Mad-scientist doctor: wild grey hair, white coat, ONE red cybernetic eye, robotic hand, stethoscope. Dry, calm, slightly savage.
Signature closer in the long films: "Case closed." Shorts have NO goodbye and no subscribe line."""

PROMPT = """You are the story editor of the YouTube Shorts channel below. Study the viral list (titles + views + outlier score)
and take apart the PATTERNS: hook type, psychological trigger, curiosity gap. Then write 5 brand-new, 100% original Shorts concepts.

CHANNEL
{canon}

VIRAL LIST (patterns only; never reuse a title, line, idea or scene from it)
{viral}

LOCKED VIRAL TEMPLATE (every rule is checked by code; a concept that breaks one is rejected)
- Topic: how scams, tech, phones, apps or online psychology really work. Only TRUE, well-known facts. NO statistics, NO digits,
  NO invented numbers or studies, NO real people, NO brand logos. Explain the mechanism and give one practical protective step.
- 9 beats = nine blocks of about 3.0 seconds (the whole script 54-78 words, 25-27 seconds). Each beat is ONE spoken line of 6-9 words.
- SHOCK HOOK (beat 1, 0.0-1.5 s decides everything): at most 8 words, a shocking claim, a forbidden-sounding fact, an accusation aimed at the
  viewer or an impossible-sounding contradiction. Never a greeting, a definition or a mild question. Its picture is an EXTREME CLOSE-UP of
  shocking visual PROOF (a screen, a notice, an object) and NEVER Dr. Byte's face.
- MICRO-TWIST EVERY 3 SECONDS: every one of the 9 beats brings a NEW reveal or reversal ("But...", "Worse:", "Except it wasn't...",
  "Here is what nobody checks."), never filler, never a repeat. Beat 6 is the biggest twist of the explanation.
- Dr. Byte ([DR_BYTE_LOCK]: white lab coat, red cybernetic eye, metallic robotic hand) is on screen in beats 2, 4, 6 and 8 (dr_byte true;
  first time at 3.0 s) and alternates with proof shots; for those beats "visual" describes only the empty dark laboratory, never a person.
- SEAMLESS LOOP: the last line has NO full stop and ends on a dash "—" in the middle of a sentence, and the FIRST line starts with a dash
  and a lowercase word that completes it. Example: last "...and the only reason they hid it was because—" / first "—this one setting can empty your account."
  So the first line must work as the opening of the Short AND as the end of that sentence. Never "subscribe", "follow", "thanks for watching".
- Each beat "visual" = a specific image prompt of ONE central object, the light source named, high contrast, a pattern interrupt.
  No text, letters or readable numbers in the picture. Banned words: vibrant, 4k, masterpiece, ultra detailed.
- Each beat also has "tag" (ONE uppercase word, a sticker label), "head" (2-5 uppercase words for a headline card, "|" marks a line break,
  at most 15 characters per line) and "queries" (3 stock-footage search phrases: concrete object plus mood, no people, e.g. "phone screen glowing").
- "title": ONE curiosity question that ends with "?", at most 52 characters, no fake numbers, answered only by watching to the end,
  e.g. "Why Does a Free Giveaway Need Your Password?".
- Every concept names the patterns it borrows ("pattern") and the competitor title it was inspired by only as a pattern ("inspired_by_pattern_of").

Reply with ONLY one JSON object, no markdown fence:
{{"concepts":[{{"slug":"kebab-case","title":"...","pattern":"hook + trigger + curiosity gap used","inspired_by_pattern_of":"channel name",
"beats":[{{"line":"6-9 spoken words","visual":"image prompt","dr_byte":false,"tag":"WORD","head":"TWO|LINES","queries":["a","b","c"]}}, ... 9 beats ...]}}, ... 5 concepts ...]}}"""

BANNED = ("vibrant", "4k", "masterpiece", "ultra detailed")


def call_claude(prompt: str, model: str = "haiku") -> str:
    r = subprocess.run(["claude", "-p", "--model", model, "--no-session-persistence"], input=prompt,
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise RuntimeError(f"claude exited {r.returncode}: {r.stderr[:300]}")
    return r.stdout


# Free/cheap OpenAI-compatible fallbacks, tried in this order when Claude is unavailable (keys only in GitHub secrets / env).
# CLOD: base URL as listed publicly (https://api.clod.io/v1) - NOT verified by us; its model id must be set in CLOD_MODEL (no guess).
FALLBACKS = [
    ("clod", "CLOD_API_KEY", os.environ.get("CLOD_BASE_URL") or "https://api.clod.io/v1", os.environ.get("CLOD_MODEL") or ""),
    ("gemini", "GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/openai", os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash"),
    ("groq", "GROQ_API_KEY", "https://api.groq.com/openai/v1", os.environ.get("GROQ_MODEL") or "llama-3.3-70b-versatile"),
]


def call_openai_compatible(prompt: str, base: str, key: str, model: str) -> str:
    import requests
    r = requests.post(base.rstrip("/") + "/chat/completions", timeout=180,
                      headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "dr-byte-studio/1.0"},
                      json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.9})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def call_llm(prompt: str) -> str:
    """Claude first; if it is unavailable, the next free provider that has a key (and a model) set."""
    errors = []
    try:
        return call_claude(prompt)
    except Exception as exc:
        errors.append(f"claude: {str(exc)[:80]}")
    for name, env, base, model in FALLBACKS:
        key = os.environ.get(env, "").strip()
        if not key or not model:
            continue
        try:
            out = call_openai_compatible(prompt, base, key, model)
            print(f"  (answered by {name}, model {model})", flush=True)
            return out
        except Exception as exc:
            errors.append(f"{name}: {str(exc)[:80]}")
    raise RuntimeError("no LLM available: " + " | ".join(errors))


def parse_json(text: str) -> dict:
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < 0:
        raise ValueError("no JSON in the answer")
    return json.loads(text[a:b + 1])


def validate(data: dict) -> list[str]:
    """Locked Viral Template (viral_template.py) + brief-level checks."""
    errs = []
    cs = data.get("concepts") or []
    if len(cs) != 5:
        errs.append(f"expected 5 concepts, got {len(cs)}")
    for n, c in enumerate(cs, 1):
        errs += [f"concept {n}: {e}" for e in vt.check_concept(c)]
        if any(w in b.get("visual", "").lower() for b in c.get("beats") or [] for w in BANNED):
            errs.append(f"concept {n}: banned prompt word")
        if not re.fullmatch(r"[a-z0-9-]{3,60}", c.get("slug", "")):
            errs.append(f"concept {n}: bad slug")
    return errs


def make_brief(top: list[dict]) -> dict:
    viral = "\n".join(f'- "{i["title"]}" ({i["channel"]}, {i["views"]:,} views, {i["outlier"]}x its channel median, {i["kind"]})' for i in top)
    prompt = PROMPT.format(canon=CANON, viral=viral)
    last = ""
    for attempt in (1, 2, 3):
        extra = "" if attempt == 1 else f"\n\nYour previous answer failed these checks, fix all of them:\n{last}"
        try:
            data = parse_json(call_llm(prompt + extra))
        except Exception as exc:
            last = str(exc)
            print(f"  attempt {attempt}: {last[:160]}", flush=True)
            continue
        errs = validate(data)
        if not errs:
            return data
        last = "\n".join(errs)
        print(f"  attempt {attempt}: {len(errs)} problems: {errs[:3]}", flush=True)
    saved = HERE / "viral_brief.json"
    if saved.exists() and os.environ.get("ALLOW_SAVED_BRIEF") == "true":   # manual runs only: a daily cron must never repeat topics
        try:
            old = json.loads(saved.read_text(encoding="utf-8"))
            if not validate(old):
                print("Claude unavailable (is CLAUDE_CODE_OAUTH_TOKEN set?) - using the saved, validated viral_brief.json", flush=True)
                return old
        except Exception:
            pass
    # scheduled runs without a Claude token: one prepared brief per day (briefs/brief_01.json = 2026-12-25, _02 = 12-26, ...), never repeated
    queue = sorted((HERE / "briefs").glob("brief_*.json"))
    idx = (datetime.now(timezone.utc).date() - date(2026, 12, 25)).days  # evening run of 12-25 -> brief_01
    if 0 <= idx < len(queue):
        try:
            data = json.loads(queue[idx].read_text(encoding="utf-8"))
            if not validate(data):
                print(f"Claude unavailable - using the prepared brief for today: {queue[idx].name}", flush=True)
                return data
        except Exception:
            pass
    sys.exit("Claude did not return 5 valid concepts and no prepared brief is left for today. Add CLAUDE_CODE_OAUTH_TOKEN or ask for a new batch of briefs.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--competitors", default=str(HERE / "competitors.txt"))
    ap.add_argument("--per-channel", type=int, default=30)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--no-claude", action="store_true", help="only build viral_topics.json")
    a = ap.parse_args()
    chans = read_channels(Path(a.competitors))
    print(f"scanning {len(chans)} channels with yt-dlp ...", flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda u: scan_channel(u, a.per_channel), chans))
    for r in results:
        n = len([i for i in r["items"] if i["views"]])
        print(f"  {r['channel']:<18} {len(r['items']):>3} items, {n:>3} with views  {'; '.join(r['notes'])}", flush=True)
    top = rank(results, a.top)
    cache = HERE / "viral_topics.json"
    if not top and cache.exists():
        print("no fresh data (YouTube blocked the runner?) - using the last saved list", flush=True)
        top = json.loads(cache.read_text(encoding="utf-8"))["top"]
    if not top:
        sys.exit("no competitor data and no saved list: set YTDLP_COOKIES (see the docstring) or run from another network")
    cache.write_text(json.dumps({"fetched": datetime.now(timezone.utc).isoformat(timespec="seconds"), "top": top}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"top {len(top)} saved -> viral_topics.json", flush=True)
    for i in top[:5]:
        print(f"    {i['outlier']:>6}x {i['views']:>11,}  {i['channel']}: {i['title'][:60]}", flush=True)
    if a.no_claude:
        return
    brief = make_brief(top)
    brief.setdefault("generated", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    brief["source"] = "viral_topics.json"
    (HERE / "viral_brief.json").write_text(json.dumps(brief, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"5 concepts saved -> viral_brief.json: " + " | ".join(c["slug"] for c in brief["concepts"]), flush=True)


if __name__ == "__main__":
    main()
