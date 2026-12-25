"""THE locked Viral Template for every Dr. Byte Short (Maria, 25.12.2026). Single source of truth: viral_spy (brief validation),
shorts_factory (edit + quality gate), youtube_uploader (title hard check) and the agents all read these numbers.

1. SHOCK HOOK   0.0-1.5 s: extreme close-up of shocking visual proof (never Dr. Byte's face) + sub_drop.wav + fast zoom-in;
                first spoken line max 8 words, no greeting/intro.
2. 3-SECOND MICRO-TWISTS: 9 beats of ~3.0 s; each one = new reveal in the text + new shot/angle + whoosh or sub_drop.
                Dr. Byte ([DR_BYTE_LOCK]: white coat, red cybernetic eye, metallic robotic hand) from 3.0 s as a small still in the bottom-right corner, where he stays.
3. SEAMLESS LOOP: last line has no full stop and ends on a dash, first line continues it; never subscribe/follow/thanks.
4. TITLE: one curiosity question, ends with "?", max 52 characters.
5. CINEMA TEMPLATE + SAFE ZONE: fixed prompt suffix on every shot; captions 2-3 words, white bold with black shadow, centred at Y = 68 %.
"""
from __future__ import annotations

import re

BEATS = 9                       # 9 blocks x ~3.0 s = 25-27 s
BLOCK_S = 3.0
HOOK_SHOT_S = 1.5
HOOK_MAX_WORDS = 8
WORDS_PER_BEAT = (5, 10)        # about 3 s of speech at the channel's voice speed
SCRIPT_WORDS = (54, 78)
TITLE_MAX = 52
DR_BEATS = {2, 4, 6, 8}         # 1-based beats where Dr. Byte is on screen (first at 3.0 s); the others are proof shots
TWIST_BEAT = 6                  # biggest reveal: sub_drop.wav (besides the hook); every other cut gets soft_whoosh.wav
TWIST_BEATS = {3, 5, 7, 9}      # red cards in card style
DR_SCREEN_W = 250               # Dr. Byte: small, bottom-right corner, stays there from 3.0 s to the end (Maria, 25.12.2026)
DR_MARGIN_X, DR_MARGIN_Y = 24, 170
CAPTION_Y = 0.68                # share of the frame height (YouTube Shorts safe zone)
CAPTION_MAX_WORDS = 3
CAPTION_HILITE = False          # captions are plain white bold + black shadow (set True for the yellow spoken word)
DR_BYTE_LOCK = ("Dr. Byte: white lab coat, one glowing red cybernetic eye, metallic robotic hand, wild grey hair, round crooked glasses "
                "(character lock, only from the reference image)")
CINE_TEMPLATE = ("ARRI Alexa Mini LF, Cooke Anamorphic lens, teal and amber color grade, 35mm film grain, chiaroscuro lighting --ar 9:16")
CTA_WORDS = re.compile(r"\b(subscribe|follow|thanks? for watching|like and|hit the bell|link in bio)\b", re.I)


def check_title(title: str) -> list[str]:
    errs = []
    if "?" not in title:
        errs.append("title must be a question (contain '?')")
    if len(title) > TITLE_MAX:
        errs.append(f"title longer than {TITLE_MAX} characters ({len(title)})")
    return errs


def assert_title(title: str) -> None:
    """Hard check used by the uploader: a bad title stops the upload instead of going public."""
    assert "?" in title, f"title is not a question: {title!r}"
    assert len(title) <= TITLE_MAX, f"title longer than {TITLE_MAX}: {title!r}"


def check_concept(c: dict) -> list[str]:
    """Every rule of the template that can be checked on the written brief."""
    errs = []
    beats = c.get("beats") or []
    lines = [b.get("line", "").strip() for b in beats]
    errs += check_title(c.get("title", ""))
    if len(beats) != BEATS:
        return errs + [f"{len(beats)} beats instead of {BEATS} (3-second blocks)"]
    words = sum(len(x.split()) for x in lines)
    if not SCRIPT_WORDS[0] <= words <= SCRIPT_WORDS[1]:
        errs.append(f"{words} spoken words (need {SCRIPT_WORDS[0]}-{SCRIPT_WORDS[1]})")
    for i, x in enumerate(lines, 1):
        n = len(x.split())
        if not WORDS_PER_BEAT[0] <= n <= WORDS_PER_BEAT[1]:
            errs.append(f"beat {i} has {n} words (a 3-second block needs {WORDS_PER_BEAT[0]}-{WORDS_PER_BEAT[1]})")
        if re.search(r"\d", x):
            errs.append(f"beat {i} contains digits (no invented numbers)")
    if len(lines[0].split()) > HOOK_MAX_WORDS:
        errs.append(f"hook longer than {HOOK_MAX_WORDS} words")
    if {k + 1 for k, b in enumerate(beats) if b.get("dr_byte")} != DR_BEATS:
        errs.append(f"dr_byte must be true in exactly beats {sorted(DR_BEATS)} (first at 3.0 s, never beat 1)")
    if any(CTA_WORDS.search(x) for x in lines):
        errs.append("subscribe/follow/thanks-for-watching is forbidden")
    if re.search(r"[.!?]\s*$", lines[-1]):
        errs.append("last line must have no full stop and end on a dash so it loops into line 1")
    elif not lines[-1].rstrip().endswith(("—", "-", "–")):
        errs.append("last line must end on a dash (—) that continues into the first line")
    if not (lines[0].startswith(("—", "-", "–")) or lines[0][:1].islower()):
        errs.append("first line must continue the last one (start with a dash and a lowercase word)")
    return errs
