#!/usr/bin/env python3
"""Renew the YouTube refresh token (needed every 7 days while the Google project is in Testing).

  python3 scripts/yt_auth.py url                 print the approval link (open it, approve, copy `code=` from the localhost URL)
  python3 scripts/yt_auth.py exchange <code>     trade the code for a refresh token and test it (read-only channel check)

Reads YT_CLIENT_ID / YT_CLIENT_SECRET from the environment. The refresh token is printed ONCE to stdout and
never written to a file; Maria puts it into the environment as YT_REFRESH_TOKEN.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request

SCOPE = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"


def need():
    cid, sec = os.environ.get("YT_CLIENT_ID"), os.environ.get("YT_CLIENT_SECRET")
    if not (cid and sec):
        sys.exit("Missing YT_CLIENT_ID / YT_CLIENT_SECRET")
    return cid, sec


def main(a):
    if len(a) < 1 or a[0] not in ("url", "exchange"):
        sys.exit(__doc__)
    cid, sec = need()
    if a[0] == "url":
        print("https://accounts.google.com/o/oauth2/auth?" + urllib.parse.urlencode({
            "client_id": cid, "redirect_uri": "http://localhost", "response_type": "code",
            "access_type": "offline", "prompt": "consent", "scope": SCOPE}))
        return
    code = urllib.parse.unquote(a[1])
    d = urllib.parse.urlencode({"code": code, "client_id": cid, "client_secret": sec,
                                "redirect_uri": "http://localhost", "grant_type": "authorization_code"}).encode()
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", d)))
        ch = json.load(urllib.request.urlopen(urllib.request.Request(
            "https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
            headers={"Authorization": "Bearer " + r["access_token"]})))
    except urllib.error.HTTPError as e:
        sys.exit("ERROR %s %s" % (e.code, e.read().decode()[:300]))
    print("channel:", ch["items"][0]["snippet"]["title"])
    print("YT_REFRESH_TOKEN=" + r["refresh_token"])


if __name__ == "__main__":
    main(sys.argv[1:])
