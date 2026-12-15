"""Dr. Byte thumbnail: a designed HTML/CSS layout rendered to a sharp 16:9 PNG, free and local.

    python scripts/thumbnail.py --text "Your *laptop* is lying" --out thumbnails/<slug>.png
    python scripts/thumbnail.py --text "47 tabs" --tag "DIAGNOSIS" --sub "chronic optimism" \
        --layout left --out thumbnails/<slug>-b.png

Words between *stars* turn yellow (without stars, the last word does). The character comes from
shorts/ref/dr-byte-reference.jpg; --character swaps it, --image puts a scene behind everything.
Rendering uses the pre-installed Chromium (scripts/render_html.cjs) at 1920x1080 by default; YouTube
takes up to 2 MB, so a JPEG copy is written when the PNG is larger. If Chromium is missing, a plain
Pillow fallback still delivers an image (--simple forces it).
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H = 1280, 720
MAX_BYTES = 2 * 1024 * 1024
CHARACTER = ROOT / "shorts" / "ref" / "dr-byte-reference.jpg"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def headline_html(text: str) -> str:
    """Escape the text and turn *word* into highlighted spans (last word if no stars)."""
    text = " ".join(text.split())
    if "*" not in text:
        head, _, last = text.rpartition(" ")
        text = f"{head} *{last}*" if head else f"*{last}*"
    parts = re.split(r"\*([^*]+)\*", text)
    out = []
    for i, part in enumerate(parts):
        if not part:
            continue
        esc = html.escape(part)
        out.append(f'<span class="hl">{esc}</span>' if i % 2 else esc)
    return "".join(out)


def build_page(text: str, tag: str, sub: str, layout: str, character: Path | None,
               scene: Path | None, accent: str) -> str:
    left = layout == "left"  # character on the left, text on the right
    char_tag = (f'<img class="char" src="{character.resolve().as_uri()}" alt="">'
                if character and character.exists() else "")
    scene_css = (f"background-image:url('{scene.resolve().as_uri()}');" if scene else "")
    sub_tag = f'<div class="sub">{html.escape(sub)}</div>' if sub else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
:root {{ --accent:{accent}; --red:#ff2d3a; --ink:#020611; --cyan:#4fd8ff; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:{W}px; height:{H}px; overflow:hidden; background:var(--ink); }}
.stage {{ position:relative; width:{W}px; height:{H}px; overflow:hidden;
  background:radial-gradient(ellipse at {'30%' if left else '70%'} 45%, #123a8c 0%, #071a45 45%, #020611 100%); }}
.scene {{ position:absolute; inset:0; background-size:cover; background-position:center; {scene_css}
  filter:saturate(1.1) brightness(.7); }}
.grid {{ position:absolute; inset:0; opacity:.55;
  background-image:linear-gradient(rgba(90,150,255,.13) 1px, transparent 1px),
                   linear-gradient(90deg, rgba(90,150,255,.13) 1px, transparent 1px);
  background-size:48px 48px; }}
.char {{ position:absolute; bottom:-70px; {'left:-60px' if left else 'right:-50px'}; height:860px;
  filter:saturate(1.15) contrast(1.06) drop-shadow(0 0 40px rgba(79,216,255,.35));
  -webkit-mask-image:linear-gradient(to {'right' if left else 'left'}, #000 62%, transparent 98%); }}
.scrim {{ position:absolute; inset:0;
  background:linear-gradient({'270deg' if left else '90deg'}, rgba(2,6,17,.96) 0%, rgba(2,6,17,.82) 38%,
             rgba(2,6,17,.25) 58%, transparent 70%); }}
.glow {{ position:absolute; width:520px; height:520px; border-radius:50%; top:60px; {'right' if left else 'left'}:40px;
  background:radial-gradient(circle, rgba(255,45,58,.22), transparent 65%); }}
.text {{ position:absolute; top:58px; bottom:58px; {'right' if left else 'left'}:62px; width:660px;
  display:flex; flex-direction:column; justify-content:center; gap:22px;
  align-items:{'flex-end' if left else 'flex-start'}; text-align:{'right' if left else 'left'}; }}
.tag {{ display:inline-flex; align-items:center; gap:12px; padding:10px 20px 10px 16px; border-radius:8px;
  background:var(--red); color:#fff; font:800 26px/1 'JetBrains Mono', monospace; letter-spacing:.14em;
  box-shadow:0 0 0 3px rgba(0,0,0,.6), 0 10px 30px rgba(255,45,58,.45); text-transform:uppercase; }}
.tag::before {{ content:""; width:14px; height:14px; border-radius:50%; background:#fff;
  box-shadow:0 0 12px #fff; }}
.head {{ width:100%; max-height:450px; overflow:hidden; color:#fff; text-transform:uppercase;
  font-family:'Inter Display','Inter',sans-serif; font-weight:900; line-height:.93; letter-spacing:-.025em;
  -webkit-text-stroke:12px #000; paint-order:stroke fill; overflow-wrap:normal;
  text-shadow:0 8px 0 #000, 0 18px 40px rgba(0,0,0,.7); }}
.hl {{ color:var(--accent); }}
.sub {{ color:var(--cyan); font:700 28px/1.2 'JetBrains Mono', monospace; letter-spacing:.06em;
  text-transform:uppercase; text-shadow:0 3px 0 #000; }}
.brand {{ position:absolute; bottom:30px; {'right' if left else 'left'}:62px; display:flex; align-items:center; gap:12px;
  color:rgba(255,255,255,.85); font:800 22px/1 'JetBrains Mono', monospace; letter-spacing:.2em; }}
.brand svg {{ width:90px; height:26px; }}
</style></head><body><div class="stage">
<div class="scene"></div><div class="grid"></div><div class="glow"></div>
{char_tag}<div class="scrim"></div>
<div class="text">{'<div class="tag">' + html.escape(tag) + '</div>' if tag else ''}
<div class="head" id="head">{headline_html(text)}</div>{sub_tag}</div>
<div class="brand"><svg viewBox="0 0 90 26"><polyline fill="none" stroke="#4fd8ff" stroke-width="3"
 stroke-linejoin="round" points="0,14 26,14 32,4 40,24 47,9 52,14 90,14"/></svg>DR.&nbsp;BYTE</div>
</div><script>
document.fonts.ready.then(() => {{
  const el = document.getElementById('head');
  let size = 176;
  const fits = () => el.scrollHeight <= 450 && el.scrollWidth <= el.clientWidth + 1;
  el.style.fontSize = size + 'px';
  while (!fits() && size > 48) {{ size -= 4; el.style.fontSize = size + 'px'; }}
  window.__ready = true;
}});
</script></body></html>"""


def render_html(page: str, out_png: Path, scale: float) -> None:
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node not found")
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "thumb.html"
        src.write_text(page, encoding="utf-8")
        res = subprocess.run([node, str(ROOT / "scripts" / "render_html.cjs"), str(src), str(out_png),
                              str(W), str(H), str(scale)], capture_output=True, text=True, timeout=120)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or "render failed")


def simple_thumbnail(text: str, color: str, scene: Path | None) -> Image.Image:
    """Fallback without a browser: gradient (or scene) plus outlined text."""
    if scene:
        img = Image.open(scene).convert("RGB")
        s = max(W / img.width, H / img.height)
        img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
        l, t = (img.width - W) // 2, (img.height - H) // 2
        img = img.crop((l, t, l + W, t + H))
    else:
        img = Image.new("RGB", (W, H))
        px = img.load()
        for y in range(H):
            for x in range(W):
                k = (x / W + y / H) / 2
                px[x, y] = (int(20 + 200 * k), int(10 + 30 * (1 - k)), int(60 + 120 * (1 - k)))
    plain = text.replace("*", "").upper().strip()
    lines = textwrap.wrap(plain, width=14) or [plain]
    size = 150 if len(lines) == 1 else 120 if len(lines) == 2 else 96
    font = ImageFont.truetype(FONT, size)
    shade = Image.new("L", (W, H))
    ImageDraw.Draw(shade).rectangle([0, 0, int(W * 0.62), H], fill=150)
    img = Image.composite(Image.new("RGB", (W, H)), img, shade.filter(ImageFilter.GaussianBlur(80)))
    d = ImageDraw.Draw(img)
    y = (H - int(size * 1.1) * len(lines)) // 2
    for line in lines:
        d.text((60, y), line, font=font, fill=color, stroke_width=max(6, size // 14), stroke_fill="black")
        y += int(size * 1.1)
    return img


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text", required=True, help="2 to 5 words; *stars* mark the yellow word(s)")
    ap.add_argument("--tag", default="DIAGNOSIS", help="red label above the text ('' for none)")
    ap.add_argument("--sub", default="", help="small cyan line under the text")
    ap.add_argument("--layout", choices=["right", "left"], default="right",
                    help="where Dr. Byte stands (text goes on the other side)")
    ap.add_argument("--character", default=str(CHARACTER), help="character picture ('' for none)")
    ap.add_argument("--image", help="optional scene picture behind everything")
    ap.add_argument("--color", default="#FFE600", help="highlight colour")
    ap.add_argument("--scale", type=float, default=1.5, help="1.5 = 1920x1080, 1 = 1280x720")
    ap.add_argument("--simple", action="store_true", help="skip the browser, Pillow fallback only")
    ap.add_argument("--out", required=True, help=".png (or .jpg)")
    args = ap.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    scene = Path(args.image) if args.image else None
    character = Path(args.character) if args.character else None
    png = out.with_suffix(".png")

    rendered = False
    if not args.simple:
        try:
            render_html(build_page(args.text, args.tag, args.sub, args.layout, character, scene, args.color),
                        png, args.scale)
            rendered = True
        except Exception as exc:  # no browser here: still deliver a thumbnail
            print(f"HTML render unavailable ({exc}); using the simple fallback")
    if not rendered:
        simple_thumbnail(args.text, args.color, scene).save(png)

    final = png
    if out.suffix.lower() in (".jpg", ".jpeg") or png.stat().st_size > MAX_BYTES:
        final = out if out.suffix.lower() in (".jpg", ".jpeg") else png.with_suffix(".jpg")
        Image.open(png).convert("RGB").save(final, quality=90, optimize=True)
        if final.suffix.lower() != png.suffix.lower() and out.suffix.lower() != ".png":
            png.unlink()
    size = Image.open(final).size
    print(f"thumbnail: {final} ({size[0]}x{size[1]}, {final.stat().st_size // 1024} KB, "
          f"upload limit 2 MB)" + ("" if final.stat().st_size <= MAX_BYTES else "  TOO BIG"))


if __name__ == "__main__":
    main()
