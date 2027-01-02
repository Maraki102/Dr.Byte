#!/usr/bin/env python3
"""Instagram Reels for the daily Shorts, through the Composio Instagram connection (account dr_byte_official).

Instagram has no scheduling in its API, so this works in two steps:
  prepare  (after the Shorts are made): stores each video, creates a Reel *container* (not public yet; valid about 24 h) and
           writes it to ig_queue.json together with the clock time it should go live (the same slot as the YouTube Short).
  publish  (cron at the slot times): publishes every container whose time has come and which finished processing.
Nothing here posts anything unless `publish` is run. Needs COMPOSIO_USER_API_KEY.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
sys.path.insert(0, str(HERE))
import composio_upload as cu  # noqa: E402

QUEUE = HERE / "ig_queue.json"
SANDBOX = "/home/user/ig_upload.mp4"
IG_USER = "28828602793508231"  # dr_byte_official (MEDIA_CREATOR)


def load() -> list[dict]:
    return json.loads(QUEUE.read_text(encoding="utf-8")) if QUEUE.exists() else []


def save(q: list[dict]) -> None:
    QUEUE.write_text(json.dumps(q, indent=1, ensure_ascii=False), encoding="utf-8")


def call(slug: str, args: dict) -> dict:
    res = cu.mcp_call("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": slug, "arguments": args, "account": "instagram_musk-ngai"}],
                                                      "thought": slug}, timeout=600)
    return res


def find(text: str, key: str) -> str:
    for part in text.split(f'"{key}": "')[1:] + text.split(f'"{key}":"')[1:]:
        return part.split('"')[0]
    return ""


def store(path: Path) -> str:
    data = path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    for n, mode, b64 in cu.chunks(data):
        cu.workbench(f"import base64\nopen({SANDBOX!r},{mode!r}).write(base64.b64decode({b64!r}))\nprint('ok')", f"transfer chunk {n}")
    out = cu.workbench("import hashlib\n" f"d=open({SANDBOX!r},'rb').read()\n"
                       f"print('SHA_OK', hashlib.sha256(d).hexdigest()=={sha!r})\n"
                       f"res,err=upload_local_file({SANDBOX!r})\nprint('S3KEY', (res or {{}}).get('s3key',''))\n", "store the Reel video")
    key = cu.marker(out, "S3KEY")
    if cu.marker(out, "SHA_OK") != "True" or not key:
        raise RuntimeError(f"transfer failed: {out[-400:]}")
    return key


def prepare(file: Path, caption: str, when_utc: str) -> dict:
    key = store(file)
    res = call("INSTAGRAM_CREATE_MEDIA_CONTAINER", {
        "ig_user_id": IG_USER, "content_type": "reel", "media_type": "REELS", "caption": caption[:2150], "share_to_feed": True, "is_ai_generated": True,
        "video_file": {"name": file.name, "mimetype": "video/mp4", "s3key": key}})
    text = json.dumps(res)
    cid = find(text, "id")
    if not cid or '"successful": false' in text.split('"results"')[-1][:200]:
        raise RuntimeError(f"no container: {text[:700]}")
    return {"file": file.name, "container_id": cid, "publishAt": when_utc, "caption": caption[:80], "status": "pending"}


def cmd_prepare(a) -> int:
    sys.path.insert(0, str(HERE))
    import youtube_uploader as yu
    out = Path(a.dir)
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    yt = json.loads((out / "uploaded.json").read_text(encoding="utf-8")) if (out / "uploaded.json").exists() else {}
    slots = a.times.split(",") if a.times else yu.slot_times(a.slots, len(manifest["shorts"]))
    q = load()
    have = {e["file"] + e["publishAt"] for e in q}
    rc = 0
    for i, m in enumerate(manifest["shorts"]):
        if m["status"] != "ok":
            print(f"skip {m['file']}: {m['status']}")
            continue
        when = slots[i] if a.times else (yt.get(m["file"], {}).get("publishAt") or slots[i])
        if m["file"] + when in have:
            continue
        e = None
        for attempt in (1, 2, 3):
            try:
                e = prepare(out / m["file"], m["description"], when)
                break
            except Exception as exc:
                print(f"Instagram prepare failed for {m['file']} (try {attempt}): {exc}")
        if e is None:
            rc = 3
            continue
        q.append(e)
        save(q)
        print(f"prepared {m['file']} -> container {e['container_id']} goes live {when}")
    return rc


def cmd_publish(a) -> int:
    q = load()
    now = dt.datetime.now(dt.timezone.utc)
    rc = 0
    for e in q:
        if e["status"] != "pending":
            continue
        due = dt.datetime.strptime(e["publishAt"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
        if due - dt.timedelta(minutes=a.early) > now:
            continue
        if now - due > dt.timedelta(hours=23):
            e["status"] = "expired"
            print(f"{e['file']}: container too old, dropped")
            continue
        st = json.dumps(call("INSTAGRAM_GET_POST_STATUS", {"creation_id": e["container_id"]}))
        if "FINISHED" not in st:
            code = find(st, 'status_code') or st[:200]
            print(f"{e['file']}: not ready ({code})")
            if code in ("ERROR", "EXPIRED"):   # Instagram will never finish this container: stop retrying it, do not fail the job
                e["status"] = "error"
            else:
                rc = 3
            continue
        if a.dry_run:
            print(f"DRY RUN: would publish {e['file']}")
            continue
        res = json.dumps(call("INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH", {"ig_user_id": IG_USER, "creation_id": e["container_id"]}))
        mid = find(res, "id")
        if mid and '"successful": true' in res:
            e["status"], e["media_id"] = "published", mid
            print(f"published {e['file']} -> media {mid}")
        else:
            e["status"] = "error"
            print(f"{e['file']}: publish failed: {res[:600]}")
            rc = 3
    save(q)
    return rc


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--dir", default=str(HERE / "output"))
    p.add_argument("--slots", default="10:00,12:00,14:00,17:00,19:00")
    p.add_argument("--times", default="", help="override: comma list of UTC times (2026-12-25T11:00:00.000Z,...), one per Short")
    p.set_defaults(fn=cmd_prepare)
    u = sub.add_parser("publish")
    u.add_argument("--early", type=int, default=10, help="minutes before the slot that publishing is already allowed")
    u.add_argument("--dry-run", action="store_true")
    u.set_defaults(fn=cmd_publish)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
