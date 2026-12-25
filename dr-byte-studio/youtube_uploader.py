#!/usr/bin/env python3
"""YouTube Auto-Uploader: uploads the Shorts from shorts_factory.py as PRIVATE with a scheduled publishAt (official Google API).

    python3 dr-byte-studio/youtube_uploader.py [--dir dr-byte-studio/output] [--offsets 2,6,10,14,18] [--dry-run] [--include-review]

Two ways to log in, no browser either way:
  1. Composio (default when COMPOSIO_USER_API_KEY is set): goes through scripts/composio_upload.py to the Dr. Byte channel
     (the same path the daily task uses, so no Google Cloud project, no OAuth token and no 7-day expiry).
     The "altered or synthetic content" switch is not available there, so the description carries "Some scenes are AI-generated."
  2. Google API directly: env YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (get_yt_token.py). Note: Google projects made after
     July 2020 that never passed Google's API audit can only upload as private, so scheduled publishing may not happen there.
Each Short is uploaded with privacyStatus=private and publishAt = run time + 2h, 6h, 10h, 14h, 18h; YouTube makes it public at that
moment. English title/description/audio language, "altered or synthetic content" = yes, not made for kids.
Safety: Shorts whose status is "needs_review" (failed a quality gate) are NOT uploaded unless --include-review.
Already uploaded files are remembered in uploaded.json (a re-run never uploads twice).
Quota: one upload costs 1600 of the 10000 free daily API units, so 5 Shorts per day fit; do not add more.
Exit codes: 0 ok, 2 missing credentials, 3 API error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import viral_template as vt  # noqa: E402  (locked Viral Template: title hard check)

HERE = Path(__file__).resolve().parent
TOKEN_URI = "https://oauth2.googleapis.com/token"


def publish_times(offsets: list[float], now: dt.datetime | None = None) -> list[str]:
    now = now or dt.datetime.now(dt.timezone.utc)
    return [(now + dt.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%S.000Z") for h in offsets]


def slot_times(slots: str, count: int, now: dt.datetime | None = None, margin_min: int = 45) -> list[str]:
    """The next `count` clock-time slots in Europe/Zurich (e.g. '10:00,12:00,14:00,17:00,19:00'), at least margin_min from now."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Zurich")
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(tz)
    hm = [tuple(int(x) for x in t.split(":")) for t in slots.split(",")]
    out, day = [], now.date()
    while len(out) < count:
        for h, m in hm:
            t = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=tz)
            if t > now + dt.timedelta(minutes=margin_min) and len(out) < count:
                out.append(t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"))
        day += dt.timedelta(days=1)
    return out


def body_for(meta: dict, publish_at: str) -> dict:
    vt.assert_title(meta["title"])   # locked template: every title is a curiosity question, max 52 characters
    title = meta["title"][:100]
    return {
        "snippet": {"title": title, "description": meta["description"][:4900], "tags": meta.get("tags", [])[:15],
                    "categoryId": "24", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "private", "publishAt": publish_at, "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True},
    }


def service():
    cid, sec, ref = (os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    if not (cid and sec and ref):
        print("missing YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN (add them as GitHub secrets; get_yt_token.py makes the token)")
        sys.exit(2)
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials(None, refresh_token=ref, client_id=cid, client_secret=sec, token_uri=TOKEN_URI,
                        scopes=["https://www.googleapis.com/auth/youtube.upload"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload(yt, path: Path, body: dict) -> str:
    from googleapiclient.http import MediaFileUpload
    media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return resp["id"]


def upload_composio(path: Path, meta: dict, publish_at: str) -> str:
    """Upload through scripts/composio_upload.py (private + YouTube publishes at publish_at). Returns the video id."""
    import subprocess
    import tempfile
    script = HERE.parent / "scripts" / "composio_upload.py"
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(meta["description"][:4900])
        desc = f.name
    try:
        r = subprocess.run([sys.executable, str(script), "--file", str(path), "--title", meta["title"][:100],
                            "--description-file", desc, "--tags", ",".join(meta.get("tags", [])[:15]),
                            "--category", "24", "--publish-at", publish_at],
                           capture_output=True, text=True, timeout=1800)
    finally:
        os.unlink(desc)
    out = r.stdout + r.stderr
    vid = next((l.split()[1] for l in out.splitlines() if l.startswith("VIDEO_ID ")), "")
    if r.returncode == 6 and vid:
        raise RuntimeError(f"UNSCHEDULED video https://youtube.com/shorts/{vid} is on the channel as PRIVATE without a publish time"
                           f"{' (YouTube API daily quota used up)' if 'quotaExceeded' in out else ''}: {out[-300:]}")
    if r.returncode not in (0,) or not vid:
        raise RuntimeError(f"composio_upload exit {r.returncode} (5 = wrong channel, 6 = uploaded but not scheduled): {out[-500:]}")
    return vid


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=str(HERE / "output"))
    ap.add_argument("--slots", default="10:00,12:00,14:00,17:00,19:00", help="daily publish times, Europe/Zurich")
    ap.add_argument("--offsets", default="", help="alternative: hours after now for each Short (overrides --slots)")
    ap.add_argument("--dry-run", action="store_true", help="print what would be uploaded, change nothing")
    ap.add_argument("--include-review", action="store_true")
    a = ap.parse_args()
    d = Path(a.dir)
    manifest = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    log_path = d / "uploaded.json"
    done = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {}
    if a.offsets:
        times = publish_times([float(x) for x in a.offsets.split(",")])
    else:
        times = slot_times(a.slots, len(manifest["shorts"]))
    shorts = manifest["shorts"]
    todo = []
    for i, m in enumerate(shorts):
        if m["file"] not in done and (m["status"] == "ok" or a.include_review):
            vt.assert_title(m["title"])   # hard stop before anything is uploaded
        if m["file"] in done:
            print(f"skip {m['file']}: already uploaded ({done[m['file']]['id']})")
        elif m["status"] != "ok" and not a.include_review:
            print(f"skip {m['file']}: {m['status']} - {'; '.join(m['problems'])}")
        elif i >= len(times):
            print(f"skip {m['file']}: no free time slot")
        else:
            todo.append((m, times[i]))
    if a.dry_run or not todo:
        for m, t in todo:
            print(f"DRY RUN: {m['file']}  '{m['title']}'  -> public at {t}")
        print(f"{len(todo)} to upload")
        return
    use_composio = bool(os.environ.get("COMPOSIO_USER_API_KEY"))
    if use_composio:
        print("login: Composio (COMPOSIO_USER_API_KEY)")
    else:
        yt = service()
        from googleapiclient.errors import HttpError
    for m, t in todo:
        try:
            vid = upload_composio(d / m["file"], m, t) if use_composio else upload(yt, d / m["file"], body_for(m, t))
        except RuntimeError as exc:
            print(f"Composio error on {m['file']}: {exc}")
            if "quotaExceeded" in str(exc) or "UNSCHEDULED" in str(exc):
                print("STOPPED: the YouTube API quota is used up (it resets at about 09:00 Zurich time). The remaining Shorts were NOT "
                      "uploaded; they stay in the Artifact. Run the workflow again after the reset.")
            sys.exit(3)
        except Exception as exc:
            if use_composio:
                raise
            print(f"API error on {m['file']}: {exc}")
            sys.exit(3)
        done[m["file"]] = {"id": vid, "publishAt": t, "title": m["title"]}
        log_path.write_text(json.dumps(done, indent=1), encoding="utf-8")
        print(f"uploaded {m['file']} -> https://youtube.com/shorts/{vid}  (private, goes public {t})")


if __name__ == "__main__":
    main()
