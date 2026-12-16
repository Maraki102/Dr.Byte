#!/usr/bin/env python3
"""Upload a video to YouTube (YouTube Data API v3), always PRIVATE.

Credentials only from environment variables (never in git):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN

Commands:
  check                          read the channel name (read-only, proves the login works)
  upload FILE --title T --description-file D [--tags a,b] [--thumbnail IMG]
         [--publish-at ISO_UTC | --daily-18] [--ai-disclosure] [--dry-run]

A video is never made public here. --publish-at / --daily-18 only set a schedule
(privacyStatus stays "private" until YouTube flips it at that time).
Exit codes: 0 ok, 2 missing credentials, 3 API error.
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com"


class UploadError(Exception):
    pass


def next_18_zurich(now=None):
    """ISO UTC string of the next 18:00 Europe/Zurich (today if still ahead by 10+ min)."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Zurich")
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(tz)
    target = now.replace(hour=18, minute=0, second=0, microsecond=0)
    if target - now < dt.timedelta(minutes=10):
        target += dt.timedelta(days=1)
    return target.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def build_metadata(title, description, tags, publish_at=None, ai=False):
    if len(title) > 100:
        raise UploadError("title longer than 100 characters")
    status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False}
    if ai:
        status["containsSyntheticMedia"] = True
    if publish_at:
        status["publishAt"] = publish_at
    return {
        "snippet": {"title": title, "description": description,
                    "tags": tags, "categoryId": "24"},
        "status": status,
    }


def _creds():
    cid, sec, ref = (os.environ.get(k) for k in
                     ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    if not (cid and sec and ref):
        print("Missing YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN", file=sys.stderr)
        sys.exit(2)
    return cid, sec, ref


def _open(req):
    try:
        return urllib.request.urlopen(req, timeout=600)
    except urllib.error.HTTPError as e:
        raise UploadError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}")


def access_token():
    cid, sec, ref = _creds()
    data = urllib.parse.urlencode({"client_id": cid, "client_secret": sec,
                                   "refresh_token": ref,
                                   "grant_type": "refresh_token"}).encode()
    return json.load(_open(urllib.request.Request(TOKEN_URL, data)))["access_token"]


def check():
    tok = access_token()
    req = urllib.request.Request(API + "/youtube/v3/channels?part=snippet&mine=true",
                                 headers={"Authorization": "Bearer " + tok})
    items = json.load(_open(req)).get("items", [])
    if not items:
        raise UploadError("login works but no channel found")
    print("OK channel:", items[0]["snippet"]["title"], items[0]["id"])


def upload(path, meta, thumbnail=None):
    tok = access_token()
    size = os.path.getsize(path)
    init = urllib.request.Request(
        API + "/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(meta).encode(), method="POST",
        headers={"Authorization": "Bearer " + tok,
                 "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4",
                 "X-Upload-Content-Length": str(size)})
    loc = _open(init).headers["Location"]
    with open(path, "rb") as f:
        put = urllib.request.Request(loc, data=f, method="PUT",
                                     headers={"Content-Length": str(size),
                                              "Content-Type": "video/mp4"})
        vid = json.load(_open(put))["id"]
    if thumbnail:
        ctype = "image/png" if thumbnail.lower().endswith(".png") else "image/jpeg"
        with open(thumbnail, "rb") as f:
            body = f.read()
        th = urllib.request.Request(
            API + "/upload/youtube/v3/thumbnails/set?videoId=" + vid, data=body,
            method="POST", headers={"Authorization": "Bearer " + tok, "Content-Type": ctype})
        try:
            _open(th)
        except UploadError as e:
            print("THUMBNAIL FAILED (video is uploaded):", e, file=sys.stderr)
    return vid


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    u = sub.add_parser("upload")
    u.add_argument("file")
    u.add_argument("--title", required=True)
    u.add_argument("--description-file", required=True)
    u.add_argument("--tags", default="")
    u.add_argument("--thumbnail")
    g = u.add_mutually_exclusive_group()
    g.add_argument("--publish-at")
    g.add_argument("--daily-18", action="store_true")
    u.add_argument("--ai-disclosure", action="store_true")
    u.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "check":
            check()
            return 0
        desc = open(a.description_file, encoding="utf-8").read()
        tags = [t.strip() for t in a.tags.split(",") if t.strip()]
        pub = next_18_zurich() if a.daily_18 else a.publish_at
        meta = build_metadata(a.title, desc, tags, pub, a.ai_disclosure)
        if a.dry_run:
            print(json.dumps(meta, indent=2, ensure_ascii=False))
            return 0
        vid = upload(a.file, meta, a.thumbnail)
        print("VIDEO_ID", vid, "https://youtu.be/" + vid, "(private" +
              (f", scheduled {pub}" if pub else "") + ")")
        return 0
    except UploadError as e:
        print("ERROR:", e, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
