#!/usr/bin/env python3
"""Get your YT_REFRESH_TOKEN once (works on an iPad, no local server needed).

  1. Google Cloud console -> APIs & Services -> enable "YouTube Data API v3".
  2. Credentials -> Create credentials -> OAuth client ID -> type "Desktop app". Copy Client ID and Client secret.
  3. OAuth consent screen -> set the app to "In production" (otherwise the token dies after 7 days).
     Google shows an "unverified app" warning for your own account: Advanced -> continue. That is fine.
  4. Run:  python3 dr-byte-studio/get_yt_token.py
     (or set YT_CLIENT_ID / YT_CLIENT_SECRET first; otherwise it asks for them)
  5. Open the printed link, sign in with the YouTube channel's Google account and approve.
     Your browser then shows a page "can't connect to localhost" - that is expected. Copy the WHOLE address
     from the address bar (it contains code=...) and paste it here.
  6. The refresh token is printed once. Add it with the two others as GitHub secrets
     (repo -> Settings -> Secrets and variables -> Actions): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Nothing is written to a file. Never paste these values into a chat.
"""
import getpass
import json
import os
import urllib.error
import urllib.parse
import urllib.request

SCOPE = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
REDIRECT = "http://localhost:8080/"


def main() -> None:
    cid = os.environ.get("YT_CLIENT_ID") or input("Client ID: ").strip()
    sec = os.environ.get("YT_CLIENT_SECRET") or getpass.getpass("Client secret (hidden): ").strip()
    q = urllib.parse.urlencode({"client_id": cid, "redirect_uri": REDIRECT, "response_type": "code", "scope": SCOPE,
                                "access_type": "offline", "prompt": "consent"})
    print("\nOpen this link, approve, then copy the whole address of the page that fails to load:\n")
    print("https://accounts.google.com/o/oauth2/v2/auth?" + q + "\n")
    pasted = input("Paste the address (or just the code): ").strip()
    code = urllib.parse.parse_qs(urllib.parse.urlparse(pasted).query).get("code", [pasted])[0]
    data = urllib.parse.urlencode({"code": code, "client_id": cid, "client_secret": sec, "redirect_uri": REDIRECT,
                                   "grant_type": "authorization_code"}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data), timeout=30) as r:
            tok = json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Google refused the code: {e.read().decode()[:300]}\nStart again; each code works once.")
    if "refresh_token" not in tok:
        raise SystemExit("No refresh token came back. Remove the app at myaccount.google.com/permissions and start again.")
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                                 headers={"Authorization": "Bearer " + tok["access_token"]})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            items = json.load(r).get("items", [])
        print("\nLogin works. Channel:", items[0]["snippet"]["title"] if items else "(none found - pick the right Google account)")
    except urllib.error.HTTPError as e:
        print("\n(channel check failed:", e.code, ")")
    print("\nYT_REFRESH_TOKEN =", tok["refresh_token"])
    print("\nAdd it as a GitHub secret now. It is not saved anywhere else.")


if __name__ == "__main__":
    main()
