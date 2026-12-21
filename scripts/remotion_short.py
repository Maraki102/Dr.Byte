#!/usr/bin/env python3
"""Render a Dr. Byte Short with the Remotion template (my-video/src/short).

    python scripts/remotion_short.py videos/<slug> --keywords password,forty,skips,useless,lost,fifty

Needs in videos/<slug>/: voice.mp3 + words.json (scripts/voiceover.py) and broll.json with its broll-parts/
(scripts/broll.py build). A shot in broll.json may carry extras: "label" (yellow tag), "shake" (camera shake),
"card" (text card when there is no footage) or "image" (a still, e.g. Dr. Byte's reference picture).
Output: videos/<slug>/final.mp4 (1080x1920, 30 fps, voice + whoosh/pop SFX), then run scripts/audio_mix.py
for the music bed and -14 LUFS (no extra SFX: they are already in).

SFX are generated locally (audio_mix.make_whoosh / make_pop): Pixabay has no sound-effect API.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_mix import _write_wav, make_pop, make_whoosh  # noqa: E402
from voiceover import attach_punctuation  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "my-video"
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"
MOTIONS = ["in", "left", "out", "right", "in", "up"]


def build_props(vdir: Path, keywords: list[str]) -> dict:
    slug = vdir.name
    pub = APP / "public" / slug
    shutil.rmtree(pub, ignore_errors=True)
    pub.mkdir(parents=True)
    sfx_dir = APP / "public" / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    for i in range(3):
        _write_wav(sfx_dir / f"whoosh{i}.wav", make_whoosh(seed=3 + i))
    _write_wav(sfx_dir / "pop.wav", make_pop())

    words = json.loads((vdir / "words.json").read_text())
    script = vdir / "script.txt"
    if script.exists():
        words = attach_punctuation(words, script.read_text(encoding="utf-8").strip())
    shutil.copy(vdir / "voice.mp3", pub / "voice.mp3")
    plan = json.loads((vdir / "broll.json").read_text())
    duration = round(words[-1]["end"] + 0.15, 3)
    shots, sfx = [], []
    for i, s in enumerate(plan["shots"]):
        src = None
        if s.get("clip"):
            shutil.copy(ROOT / s["clip"] if not Path(s["clip"]).is_absolute() else s["clip"], pub / f"shot-{i:02d}.mp4")
            src = f"{slug}/shot-{i:02d}.mp4"
        elif s.get("image"):
            ext = Path(s["image"]).suffix
            shutil.copy(ROOT / s["image"], pub / f"img-{i:02d}{ext}")
            src = f"{slug}/img-{i:02d}{ext}"
        end = plan["shots"][i + 1]["start"] if i + 1 < len(plan["shots"]) else duration
        shots.append({"src": src, "start": s["start"], "end": end, "motion": MOTIONS[i % len(MOTIONS)],
                      "shake": bool(s.get("shake")), "label": s.get("label"), "cardText": s.get("card")})
        if i > 0:  # whoosh just before every cut, pop when a label appears
            sfx.append({"src": f"sfx/whoosh{i % 3}.wav", "at": round(max(0, s["start"] - 0.12), 3), "volume": 0.5})
        if s.get("label"):
            sfx.append({"src": "sfx/pop.wav", "at": round(s["start"] + 0.1, 3), "volume": 0.7})
    return {"voice": f"{slug}/voice.mp3", "durationSec": duration, "words": words, "shots": shots,
            "sfx": sfx, "keywords": [k.strip().lower() for k in keywords if k.strip()]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video_dir")
    ap.add_argument("--keywords", default="")
    ap.add_argument("--out", help="default: <video_dir>/final.mp4")
    ap.add_argument("--still", type=float, help="render one frame at this second to <video_dir>/still.png instead")
    args = ap.parse_args()
    vdir = Path(args.video_dir).resolve()
    props = build_props(vdir, args.keywords.split(","))
    pfile = vdir / "remotion-props.json"
    pfile.write_text(json.dumps(props, indent=1))
    base = ["npx", "remotion"]
    common = ["src/index.ts", "DrByteShort", f"--props={pfile}", f"--browser-executable={CHROME}",
              "--chrome-mode=chrome-for-testing", "--log=warn"]
    if args.still is not None:
        cmd = base + ["still", *common, str(vdir / "still.png"), f"--frame={round(args.still * 30)}"]
    else:
        cmd = base + ["render", *common, args.out or str(vdir / "final.mp4"),
                      "--codec=h264", "--crf=18", "--concurrency=4"]
    subprocess.run(cmd, cwd=APP, check=True)


if __name__ == "__main__":
    main()
