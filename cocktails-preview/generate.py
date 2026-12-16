"""Batch-make the missing Academy cocktail photos from prompts.json, then rebuild the gallery.

    python cocktails-preview/generate.py --backend cloudflare [--limit N] [--only id1,id2]
    python cocktails-preview/generate.py --backend hf          # free ZeroGPU quota, a few photos a day
    python cocktails-preview/generate.py --gallery-only

- Resumable: a drink whose <id>.webp already exists is skipped (delete the file to redo it).
- Output per drink: <id>.webp (880x1100, 4:5 like public/cards) and <id>-sm.webp (320x400).
- cloudflare: Workers AI @cf/black-forest-labs/flux-1-schnell (free daily allowance). Needs CLOUDFLARE_ACCOUNT_ID;
  the API token is a network secret on the environment (injected by the proxy), never in git or chat.
- Nothing here uploads to Supabase or Netlify; that is a separate step after Maria's OK.
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 880, 1100
PLACEHOLDER = "cf_placeholder_replaced_by_proxy"


class QuotaError(Exception):
    pass


def to_webp(raw: bytes, dest: Path) -> None:
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    # center crop to 4:5, then scale
    w, h = im.size
    if w / h > W / H:
        nw = int(h * W / H)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w * H / W)
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im.resize((W, H), Image.LANCZOS).save(dest, "WEBP", quality=82)
    im.resize((320, 400), Image.LANCZOS).save(dest.with_name(dest.stem + "-sm.webp"), "WEBP", quality=78)


def cloudflare(prompt: str, seed: int) -> bytes:
    acct = os.environ.get("CLOUDFLARE_ACCOUNT_ID")
    if not acct:
        sys.exit("CLOUDFLARE_ACCOUNT_ID is not set")
    token = os.environ.get("CLOUDFLARE_API_TOKEN") or PLACEHOLDER
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    body = json.dumps({"prompt": prompt[:2048], "steps": 8, "seed": seed}).encode()
    req = urllib.request.Request(url, body, {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        text = e.read().decode(errors="replace")[:400]
        if e.code == 429 or "neuron" in text.lower() or "limit" in text.lower():
            raise QuotaError(text)
        raise RuntimeError(f"HTTP {e.code}: {text}")
    return base64.b64decode(data["result"]["image"])


def hf(prompt: str, seed: int, tmp: Path) -> bytes:
    r = subprocess.run([sys.executable, str(HERE.parent / "scripts" / "flux_image.py"), "--prompt", prompt,
                        "--size", "896x1120", "--seed", str(seed), "--out", str(tmp)], capture_output=True, text=True)
    if r.returncode == 3:
        raise QuotaError(r.stdout.strip()[-300:])
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout)[-300:])
    return tmp.read_bytes()


def gallery(items: list[dict]) -> None:
    done = sum((HERE / f"{x['id']}.webp").exists() for x in items)
    cards = []
    for x in items:
        has = (HERE / f"{x['id']}.webp").exists()
        img = (f'<img src="{x["id"]}-sm.webp" data-full="{x["id"]}.webp" alt="{html.escape(x["name"])}" loading="lazy">'
               if has else '<span class="todo">pending</span>')
        cards.append(f'<li class="{"ok" if has else "no"}"><a href="{x["id"]}.webp" target="_blank">{img}</a>'
                     f'<b>{html.escape(x["name"])}</b><small>{html.escape(x["id"])} · {x["glass"]}</small></li>')
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Cocktail photo preview</title>
<style>
:root{{--bg:#0e0c0a;--card:#1a1612;--ink:#f3ead8;--mute:#a8987c;--gold:#d8b46a;--line:#3a3026}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;padding:24px 16px}}
h1{{font-size:1.4rem;margin:0 0 .3rem;color:var(--gold)}}p{{margin:0 0 1rem;color:var(--mute)}}
label{{color:var(--mute);font-size:.9rem}}
ul{{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:14px}}
li{{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}}
li a{{display:block;aspect-ratio:4/5;background:#000}}li img{{width:100%;height:100%;object-fit:cover;display:block}}
li b{{padding:.5rem .6rem 0;font-size:.95rem}}li small{{padding:0 .6rem .6rem;color:var(--mute);font-size:.78rem}}
.todo{{display:grid;place-items:center;height:100%;color:var(--mute);font-size:.85rem}}
body.hide li.no{{display:none}}
</style></head><body>
<h1>Clement's Bar Academy · photo preview</h1>
<p>{done} of {len(items)} drinks done. Nothing here is on the live site yet. Tap a photo to see it full size.</p>
<p><label><input type="checkbox" onchange="document.body.classList.toggle('hide',this.checked)"> show only finished photos</label></p>
<ul>{''.join(cards)}</ul></body></html>"""
    (HERE / "index.html").write_text(page)
    print(f"gallery: {done}/{len(items)} -> {HERE / 'index.html'}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=["cloudflare", "hf"])
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--only", default="")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--gallery-only", action="store_true")
    a = ap.parse_args()
    items = json.loads((HERE / "prompts.json").read_text())
    if a.gallery_only or not a.backend:
        return gallery(items)
    only = {s for s in a.only.split(",") if s}
    todo = [x for x in items if (not only or x["id"] in only) and not (HERE / f"{x['id']}.webp").exists()]
    if a.limit:
        todo = todo[: a.limit]
    log = HERE / "generate.log"
    made = 0
    for i, x in enumerate(todo, 1):
        try:
            raw = cloudflare(x["prompt"], a.seed) if a.backend == "cloudflare" else hf(x["prompt"], a.seed, HERE / ".tmp.png")
            to_webp(raw, HERE / f"{x['id']}.webp")
            made += 1
            msg = f"ok {x['id']}"
        except QuotaError as e:
            msg = f"QUOTA after {made} photos: {e}"
            print(msg)
            with log.open("a") as f:
                f.write(f"{time.strftime('%F %T')} {msg}\n")
            break
        except Exception as e:  # one bad drink must not stop the batch
            msg = f"FAIL {x['id']}: {e}"
        print(f"[{i}/{len(todo)}] {msg}", flush=True)
        with log.open("a") as f:
            f.write(f"{time.strftime('%F %T')} {msg}\n")
        if i % 10 == 0:
            gallery(items)
    gallery(items)


if __name__ == "__main__":
    main()
