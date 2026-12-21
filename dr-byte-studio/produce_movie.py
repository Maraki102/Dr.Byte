#!/usr/bin/env python3
"""Dr. Byte Studio: fully automatic 45-minute film pipeline built on headless `claude -p` calls.

    python3 dr-byte-studio/produce_movie.py --topic "Why your phone knows you are broke"
    python3 dr-byte-studio/produce_movie.py --resume dr-byte-studio/productions/<folder>   # continue after a stop
    python3 dr-byte-studio/produce_movie.py --topic "..." --dry-run                       # show the plan, call nothing

Every step is a NEW `claude -p` process (no history, so tokens stay low). Each step only sees the files its agent may read
(`agents/0X_*.md` + `dr_byte_canon.md` + the small state files); finished steps are skipped on --resume.
Rate limits: the step waits (60 s, doubling to 15 min) and retries, up to --max-wait-hours in total.
Output folder: productions/<timestamp>_<topic>/  ->  story_bible.json, act_01..06.md, voiceover_01..06.txt, storyboard_01..06.csv,
state_summary.json, youtube_meta.md, FULL_MOVIE_45MIN.md, FULL_STORYBOARD.csv.
Cost note: this uses your Claude usage (6 sonnet acts + cheap haiku steps). Nothing is uploaded or published.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACTS = 6
WORDS_PER_ACT = 1150
RATE_PATTERNS = re.compile(r"rate.?limit|usage limit|429|overloaded|too many requests|try again later|limit reached", re.I)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "film"


def bar(done: int, total: int, label: str, started: float) -> None:
    width = 30
    filled = int(width * done / total)
    elapsed = time.time() - started
    eta = (elapsed / done) * (total - done) if done else 0
    sys.stdout.write(f"\r[{'#' * filled}{'.' * (width - filled)}] {done}/{total}  {label:<34} elapsed {elapsed / 60:4.1f} min  eta {eta / 60:4.1f} min   ")
    sys.stdout.flush()
    if done == total:
        print()


def spoken_words(text: str) -> int:
    body = [ln for ln in text.splitlines() if not re.match(r"\s*(##|\[SCENE|\[BEAT|#)", ln)]
    return len(re.findall(r"[A-Za-z0-9']+", " ".join(body)))


class Runner:
    def __init__(self, folder: Path, max_wait_h: float, dry: bool):
        self.dir, self.deadline_s, self.dry, self.waited = folder, max_wait_h * 3600, dry, 0.0

    def claude(self, agent: str, model: str, task: str, outputs: list[str], check=None) -> None:
        if all((self.dir / o).exists() for o in outputs):
            return  # finished earlier (resume)
        if self.dry:
            print(f"\n  [dry-run] {model:6} {agent} -> {', '.join(outputs)}")
            return
        prompt = (HERE / "agents" / agent).read_text(encoding="utf-8") + "\n\n# TASK\n" + task + \
            "\nWork in the current folder. Write the output files with the Write tool, then reply with the single word DONE."
        wait = 60
        for attempt in range(1, 8):
            res = subprocess.run(
                ["claude", "-p", "--model", model, "--no-session-persistence", "--permission-mode", "acceptEdits",
                 "--allowedTools", "Read", "Write", "--output-format", "text"],
                input=prompt, text=True, capture_output=True, cwd=self.dir)
            blob = (res.stdout or "") + (res.stderr or "")
            missing = [o for o in outputs if not (self.dir / o).exists()]
            if res.returncode != 0 and RATE_PATTERNS.search(blob):
                if self.waited + wait > self.deadline_s:
                    sys.exit(f"\nRate limit and the wait budget is used up. Continue later with --resume {self.dir}")
                print(f"\n  rate limit on {agent}; waiting {wait // 60} min ...")
                time.sleep(wait)
                self.waited += wait
                wait = min(wait * 2, 900)
                continue
            if not missing and (check is None or check(self.dir)):
                return
            print(f"\n  {agent}: attempt {attempt} gave no valid output ({missing or 'check failed'}); retrying")
            for o in outputs:  # a bad file must not count as finished (the running state file is kept)
                if o != "state_summary.json":
                    (self.dir / o).unlink(missing_ok=True)
            time.sleep(5)
        sys.exit(f"\n{agent} failed 7 times. Fix the cause and continue with --resume {self.dir}")


def act_check(n: int):
    def check(d: Path) -> bool:
        w = spoken_words((d / f"act_{n:02d}.md").read_text(encoding="utf-8"))
        ok = abs(w - WORDS_PER_ACT) <= WORDS_PER_ACT * 0.05
        if not ok:
            print(f"\n  act {n}: {w} words (need {WORDS_PER_ACT} +/-5%)")
        return ok
    return check


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--topic")
    ap.add_argument("--resume", help="existing production folder")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-wait-hours", type=float, default=6.0)
    args = ap.parse_args()
    if not args.topic and not args.resume:
        ap.error("give --topic or --resume")

    if args.resume:
        folder = Path(args.resume).resolve()
    else:
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
        folder = HERE / "productions" / f"{stamp}_{slug(args.topic)}"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "topic.txt").write_text(args.topic, encoding="utf-8")
    topic = (folder / "topic.txt").read_text(encoding="utf-8").strip() if (folder / "topic.txt").exists() else args.topic
    shutil.copy(HERE / "dr_byte_canon.md", folder / "dr_byte_canon.md")
    print(f"production: {folder}\ntopic: {topic}")

    total = 1 + ACTS * 3 + 1
    done, started = 0, time.time()
    run = Runner(folder, args.max_wait_hours, args.dry_run)

    def step(label: str) -> None:
        nonlocal done
        done += 1
        bar(done, total, label, started)

    run.claude("01_showrunner.md", "sonnet", f'Topic of the film: "{topic}".', ["story_bible.json"])
    step("showrunner: story bible")
    for n in range(1, ACTS + 1):
        run.claude("02_screenwriter.md", "sonnet", f"Write act N={n}.", [f"act_{n:02d}.md"], act_check(n))
        step(f"act {n}: screenplay")
        run.claude("04_state_updater.md", "haiku", f"Update the state after act N={n}.",
                   ["state_summary.json", f"voiceover_{n:02d}.txt"])
        step(f"act {n}: state + voiceover")
        run.claude("03_cinematographer.md", "haiku", f"Make the storyboard for act N={n}.", [f"storyboard_{n:02d}.csv"])
        step(f"act {n}: storyboard")
    run.claude("05_packaging.md", "haiku", "Package the film.", ["youtube_meta.md"])
    step("packaging")

    if not args.dry_run:
        full = "\n\n".join((folder / f"act_{n:02d}.md").read_text(encoding="utf-8") for n in range(1, ACTS + 1))
        (folder / "FULL_MOVIE_45MIN.md").write_text(full, encoding="utf-8")
        rows, header, offset = [], None, 0
        for n in range(1, ACTS + 1):
            with open(folder / f"storyboard_{n:02d}.csv", encoding="utf-8", newline="") as f:
                r = list(csv.reader(f))
            header = header or ["act"] + r[0]
            for row in r[1:]:
                try:  # shift act-relative times to film time
                    row[1], row[2] = str(float(row[1]) + offset), str(float(row[2]) + offset)
                except (ValueError, IndexError):
                    pass
                rows.append([str(n)] + row)
            offset += 450
        with open(folder / "FULL_STORYBOARD.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, quoting=csv.QUOTE_ALL).writerows([header] + rows)
        words = spoken_words(full)
        print(f"\nDONE: {words} spoken words (~{words / 150:.0f} min), {len(rows)} shots\n{folder}")


if __name__ == "__main__":
    main()
