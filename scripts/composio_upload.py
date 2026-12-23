#!/usr/bin/env python3
"""Upload a video to YouTube through the Composio MCP endpoint (no browser, no login).

Works unattended: it needs only COMPOSIO_USER_API_KEY (the "ck_..." key from
dashboard.composio.dev -> Sessions & API Key) in the environment, and the host
connect.composio.dev in the network allowlist.

Steps: send the MP4 in chunks into the Composio workbench, check its sha256,
store it with upload_local_file (-> s3key), then YOUTUBE_MULTIPART_UPLOAD_VIDEO.
Privacy defaults to private; the caller decides about public (CLAUDE.md gates).

  python scripts/composio_upload.py --file out.mp4 --title "..." --description-file desc.txt \
      --tags "scam,money" [--publish-at 18:00] [--account <id>] [--dry-run]

--publish-at HH:MM (Europe/Zurich, today; tomorrow if already past) or an ISO time: the video is
uploaded private and YouTube itself makes it public at that time (status.publishAt).
Only for videos that passed every gate (CLAUDE.md standing OK).

--dry-run does everything except the YouTube upload (prints the s3key).
Exit codes: 0 ok, 2 bad input, 3 transfer/storage failed, 4 upload failed, 5 wrong channel,
6 uploaded (private) but scheduling the publish time failed.
"""
import argparse
import base64
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

MCP_URL = "https://connect.composio.dev/mcp"
CHANNEL_ID = "UC7ud3lkBWj_VaKBvpiAXVEg"  # @dr.byte_official
CHUNK = 750_000  # raw bytes per workbench call
SANDBOX_PATH = "/home/user/upload.mp4"


def chunks(data: bytes, size: int = CHUNK):
    """Yield (index, mode, base64 text) for each piece of data."""
    for n, i in enumerate(range(0, len(data), size)):
        yield n, ("wb" if i == 0 else "ab"), base64.b64encode(data[i:i + size]).decode()


def mcp_call(name: str, args: dict, timeout: int = 300) -> dict:
    key = os.environ.get("COMPOSIO_USER_API_KEY", "")
    if not key:
        sys.exit("COMPOSIO_USER_API_KEY is not set (Maria adds it in the environment settings)")
    r = requests.post(
        MCP_URL,
        headers={"x-consumer-api-key": key, "Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"},
        json={"jsonrpc": "2.0", "id": 1, "method": "tools/call",
              "params": {"name": name, "arguments": args}},
        timeout=timeout,
    )
    r.raise_for_status()
    r.encoding = "utf-8"
    lines = [l[5:].strip() for l in r.text.splitlines() if l.startswith("data:")]
    for line in reversed(lines or [r.text]):
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "error" in msg:
            raise RuntimeError(msg["error"])
        text = msg["result"]["content"][0]["text"]
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            raise RuntimeError(f"non-JSON tool reply: {text[:400]}")
    raise RuntimeError(f"unreadable MCP reply: {r.text[:400]}")


def workbench(code: str, thought: str) -> str:
    res = mcp_call("COMPOSIO_REMOTE_WORKBENCH", {"code_to_execute": code, "thought": thought})
    data = res.get("data") or {}
    if data.get("error") or data.get("stderr", "").strip().startswith("Traceback"):
        raise RuntimeError(f"workbench error: {data.get('error') or data.get('stderr')}")
    return data.get("stdout", "")


def marker(stdout: str, tag: str) -> str:
    for line in stdout.splitlines():
        if line.startswith(tag):
            return line[len(tag):].strip()
    return ""


def publish_time(value: str, now: datetime | None = None) -> str:
    """'18:00' -> next 18:00 Europe/Zurich as UTC ISO; ISO strings must be in the future."""
    tz = ZoneInfo("Europe/Zurich")
    now = now or datetime.now(timezone.utc)
    if len(value) <= 5 and ":" in value:
        h, m = (int(x) for x in value.split(":"))
        local = now.astimezone(tz).replace(hour=h, minute=m, second=0, microsecond=0)
        if local <= now.astimezone(tz) + timedelta(minutes=5):
            local += timedelta(days=1)
        when = local.astimezone(timezone.utc)
    else:
        when = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if when.tzinfo is None:
            when = when.replace(tzinfo=tz)
        if when <= now + timedelta(minutes=5):
            raise ValueError("publish time must be at least 5 minutes in the future")
    return when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def schedule_publish(video_id: str, when_utc: str) -> dict:
    """Keep the video private and let YouTube publish it at when_utc (default account)."""
    return mcp_call("COMPOSIO_PROXY_EXECUTE", {
        "toolkit_slug": "youtube", "endpoint": "/videos", "method": "PUT",
        "parameters": [{"name": "part", "value": "status", "type": "query"}],
        "body": {"id": video_id, "status": {"privacyStatus": "private", "publishAt": when_utc,
                                            "selfDeclaredMadeForKids": False}}})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--description", default="")
    ap.add_argument("--description-file")
    ap.add_argument("--tags", default="")
    ap.add_argument("--category", default="27")  # Education
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    ap.add_argument("--account", default="youtube_dazy-raad", help="Composio YouTube account (two are connected, so one must be named)")
    ap.add_argument("--publish-at", default=None)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if not os.path.isfile(a.file):
        print(f"no such file: {a.file}", file=sys.stderr)
        return 2
    desc = open(a.description_file, encoding="utf-8").read() if a.description_file else a.description
    if len(a.title) > 100:
        print("title over 100 characters", file=sys.stderr)
        return 2
    publish_at = None
    if a.publish_at:
        try:
            publish_at = publish_time(a.publish_at)
        except ValueError as e:
            print(f"bad --publish-at: {e}", file=sys.stderr)
            return 2
        a.privacy = "private"
    data = open(a.file, "rb").read()
    sha = hashlib.sha256(data).hexdigest()

    try:
        for n, mode, b64 in chunks(data):
            workbench(f"import base64\nopen({SANDBOX_PATH!r},{mode!r}).write(base64.b64decode({b64!r}))\nprint('ok')",
                      f"transfer video chunk {n}")
        out = workbench(
            "import hashlib,os\n"
            f"d=open({SANDBOX_PATH!r},'rb').read()\n"
            f"print('SHA_OK', hashlib.sha256(d).hexdigest()=={sha!r})\n"
            f"res,err=upload_local_file({SANDBOX_PATH!r})\n"
            "print('S3KEY', (res or {}).get('s3key',''))\n"
            "print('UPERR', err)\n",
            "store the video for the YouTube upload")
    except Exception as e:  # network or workbench failure
        print(f"transfer failed: {e}", file=sys.stderr)
        return 3
    s3key = marker(out, "S3KEY")
    if marker(out, "SHA_OK") != "True" or not s3key:
        print(f"transfer check failed:\n{out[-800:]}", file=sys.stderr)
        return 3
    print(f"stored {len(data)} bytes, sha256 ok, s3key={s3key}")
    if a.dry_run:
        print("dry run: YouTube upload skipped")
        return 0

    args = {"title": a.title, "description": desc, "categoryId": a.category,
            "privacyStatus": a.privacy,
            "tags": [t.strip() for t in a.tags.split(",") if t.strip()],
            "videoFile": {"name": os.path.basename(a.file), "mimetype": "video/mp4", "s3key": s3key}}
    try:
        res = mcp_call("COMPOSIO_MULTI_EXECUTE_TOOL", {
            "tools": [dict({"tool_slug": "YOUTUBE_MULTIPART_UPLOAD_VIDEO", "arguments": args},
                           **({"account": a.account} if a.account else {}))],
            "thought": "upload the Dr. Byte video"}, timeout=600)
    except Exception as e:
        print(f"upload failed: {e}", file=sys.stderr)
        return 4
    text = json.dumps(res)
    vid = ""
    for key in ('"id": "', '"id":"'):
        for part in text.split(key)[1:]:
            cand = part.split('"')[0]
            if len(cand) == 11:
                vid = cand
                break
        if vid:
            break
    if not vid:
        print(f"upload returned no video id:\n{text[:1500]}", file=sys.stderr)
        return 4
    print(f"VIDEO_ID {vid}\nURL https://youtube.com/shorts/{vid}\nPRIVACY {a.privacy}")
    if CHANNEL_ID not in text:
        print(f"WARNING: channel {CHANNEL_ID} not seen in the response - check the account ({a.account})",
              file=sys.stderr)
        return 5
    if publish_at:
        try:
            res = schedule_publish(vid, publish_at)
        except Exception as e:
            print(f"scheduling failed (video stays private): {e}", file=sys.stderr)
            return 6
        if publish_at[:16] not in json.dumps(res):
            print(f"scheduling not confirmed (video stays private):\n{json.dumps(res)[:1200]}", file=sys.stderr)
            return 6
        print(f"PUBLISH_AT {publish_at} (YouTube makes it public then)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
