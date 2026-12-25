"""Own graphics for Dr. Byte Shorts (no stock footage): generic chat screens, rating stars, comparison bars, typing dots.
Every scene is a 1080x1920 PNG drawn with PIL (no logos, no brand names, no real people) in the card look: navy gradient, Anton, yellow.
Content stays in the upper 60 % of the frame (captions sit at Y = 68 %, Dr. Byte in the bottom-right corner).

A beat's `gfx` field:
  {"type": "chat",   "msgs": [["me", "text"], ["ai", "text"]], "scale": 1.0, "tag": "WORD", "hl": "ai"|"me"|null}
  {"type": "split",  "top": [msgs], "bottom": [msgs], "tag": "SAME AI"}
  {"type": "rating", "title": "HUMANS RATE THE ANSWERS", "rows": [["Agrees with you", 5], ["Corrects you", 3]]}
  {"type": "bars",   "title": "WHAT GETS REWARDED", "bars": [["AGREEMENT", 0.92, "good"], ["HONESTY", 0.28, "bad"]]}
  {"type": "typing", "text": "You're absolutely right", "tag": "AGAIN"}
"""
from __future__ import annotations

from pathlib import Path

W, H = 1080, 1920
ROOT = Path(__file__).resolve().parent.parent
ANTON = ROOT / "my-video" / "public" / "fonts" / "Anton-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
YELLOW, WHITE, ME_BLUE, AI_GREY = (255, 230, 0), (255, 255, 255), (47, 107, 255), (38, 44, 60)
GREEN, RED = (60, 220, 130), (255, 70, 80)
PALETTES = [((12, 30, 122), (3, 6, 40)), ((46, 14, 108), (8, 3, 32)), ((6, 74, 104), (2, 12, 36)), ((104, 14, 46), (28, 3, 14))]


def _bg(k: int, n: int, red: bool):
    import numpy as np
    from PIL import Image
    inner, outer = PALETTES[3] if red else PALETTES[(k + n) % 3]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W * 0.5) / (W * 0.75)) ** 2 + ((yy - H * 0.40) / (H * 0.55)) ** 2).clip(0, 1)[..., None]
    arr = np.array(inner, np.float32) * (1 - r) + np.array(outer, np.float32) * r
    arr += np.random.default_rng(k + 31 * n).normal(0, 2.2, arr.shape)
    return Image.fromarray(arr.clip(0, 255).astype("uint8"), "RGB").convert("RGBA")


def _font(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(path), int(size))


def _wrap(text: str, font, max_w: float) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def _shadow(im, box, radius=28, off=(0, 14), alpha=150):
    from PIL import Image, ImageDraw, ImageFilter
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle((x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]), radius, fill=(0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))


def _spark(d, cx, cy, r, fill):
    """Four-point 'AI spark' (generic, not a brand mark)."""
    pts = [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy), (cx + r * 0.28, cy + r * 0.28),
           (cx, cy + r), (cx - r * 0.28, cy + r * 0.28), (cx - r, cy), (cx - r * 0.28, cy - r * 0.28)]
    d.polygon(pts, fill=fill)


def _bubble(im, who: str, text: str, y: int, scale: float, glow: bool = False) -> int:
    """One chat bubble; returns the y below it."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    f = _font(SANS, 54 * scale)
    max_w = min(700 * scale, 760)
    lines = _wrap(text, f, max_w)
    tw = max(f.getlength(x) for x in lines)
    lh = int(f.size * 1.32)
    pad = int(34 * scale)
    bw, bh = int(tw + pad * 2), int(lh * len(lines) + pad * 1.5)
    ai = who == "ai"
    x0 = int(60 + 96 * min(scale, 1.2)) if ai else int(W - 60 - bw)
    box = (x0, y, x0 + bw, y + bh)
    if glow:
        from PIL import Image, ImageFilter
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((box[0] - 14, box[1] - 14, box[2] + 14, box[3] + 14), 56, fill=(255, 230, 0, 170))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(26)))
    _shadow(im, box, 46)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, 46, fill=(ME_BLUE if not ai else AI_GREY) + (255,))
    for i, ln in enumerate(lines):
        d.text((x0 + pad, y + pad * 0.75 + i * lh), ln, font=f, fill=WHITE)
    if ai:   # avatar: yellow circle with a spark
        r = int(40 * scale)
        cx, cy = 60 + r, y + r + 8
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW)
        _spark(d, cx, cy, r * 0.6, (12, 20, 60))
    return y + bh + int(36 * scale)


def _sticker(im, tag: str, xy=(36, 120)):
    from PIL import Image, ImageDraw, ImageFilter
    tf = _font(ANTON, 96)
    tw = int(tf.getlength(tag)) + 56
    st = Image.new("RGBA", (tw, 140), (0, 0, 0, 0))
    ds = ImageDraw.Draw(st)
    ds.rectangle((0, 0, tw - 1, 139), fill=YELLOW + (255,))
    ds.text((28, 4), tag, font=tf, fill=(10, 10, 10, 255))
    st = st.rotate(3, expand=True, resample=Image.BICUBIC)
    shd = Image.new("RGBA", st.size, (0, 0, 0, 0))
    shd.paste((0, 0, 0, 160), mask=st.split()[3])
    im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(8)), (xy[0] + 10, xy[1] + 16))
    im.alpha_composite(st, xy)


def _title(im, text: str, y: int, size=120, fill=YELLOW):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    f = _font(ANTON, size)
    lines = [x for x in text.split("|")]
    for i, ln in enumerate(lines):
        x = (W - f.getlength(ln)) / 2
        d.text((x + 6, y + i * size * 1.1 + 8), ln, font=f, fill=(0, 0, 0, 170))
        d.text((x, y + i * size * 1.1), ln, font=f, fill=fill)
    return y + int(len(lines) * size * 1.1)


def _stars(d, cx, cy, filled: int, total: int = 5, r: int = 44):
    import math
    gap = r * 2.35
    x0 = cx - gap * (total - 1) / 2
    for i in range(total):
        px, py = x0 + i * gap, cy
        pts = []
        for j in range(10):
            ang = -math.pi / 2 + j * math.pi / 5
            rr = r if j % 2 == 0 else r * 0.45
            pts.append((px + rr * math.cos(ang), py + rr * math.sin(ang)))
        d.polygon(pts, fill=YELLOW if i < filled else (70, 78, 105))


def render(spec: dict, dest: Path, k: int = 0, n: int = 1, red: bool = False) -> Path:
    from PIL import Image, ImageDraw
    im = _bg(k, n, red)
    t = spec.get("type", "chat")
    if t == "chat":
        sc = float(spec.get("scale", 1.0)) * 1.3
        msgs = spec["msgs"]
        # vertically centred in the upper area (y 200..1180)
        est = 0
        f = _font(SANS, 54 * sc)
        for who, tx in msgs:
            est += len(_wrap(tx, f, min(700 * sc, 760))) * int(f.size * 1.32) + int(34 * sc * 1.5) + int(36 * sc)
        y = max(200, int(690 - est / 2))
        for i, (who, tx) in enumerate(msgs):
            y = _bubble(im, who, tx, y, sc, glow=(spec.get("hl") == who and i == len(msgs) - 1))
    elif t == "split":
        y = 230
        for key, label_col in (("top", GREEN), ("bottom", RED)):
            for who, tx in spec[key]:
                y = _bubble(im, who, tx, y, 1.05, glow=(who == "ai"))
            if key == "top":
                d = ImageDraw.Draw(im)
                d.rectangle((60, y + 14, W - 60, y + 24), fill=YELLOW)
                y += 70
    elif t == "rating":
        yb = _title(im, spec.get("title", "RATE THE ANSWERS"), 210, 130)
        y = yb + 70
        d = ImageDraw.Draw(im)
        for label, n_stars in spec["rows"]:
            box = (70, y, W - 70, y + 300)
            _shadow(im, box, 36)
            d = ImageDraw.Draw(im)
            d.rounded_rectangle(box, 36, fill=AI_GREY + (255,))
            d.text((120, y + 34), label, font=_font(SANS, 62), fill=WHITE)
            _stars(d, W // 2, y + 205, int(n_stars), r=58)
            y += 360
    elif t == "bars":
        yb = _title(im, spec.get("title", "WHAT GETS REWARDED"), 220, 110)
        d = ImageDraw.Draw(im)
        base, top = 1020, yb + 70
        span = base - top
        bw = 300
        for i, (label, val, kind) in enumerate(spec["bars"]):
            x0 = 140 + i * (bw + 160)
            h = int(span * float(val))
            col = GREEN if kind == "good" else RED
            _shadow(im, (x0, base - h, x0 + bw, base), 22)
            d = ImageDraw.Draw(im)
            d.rounded_rectangle((x0, base - h, x0 + bw, base), 22, fill=col + (255,))
            lf = _font(ANTON, 76)
            d.text((x0 + (bw - lf.getlength(label)) / 2, base + 16), label, font=lf, fill=WHITE)
    elif t == "typing":
        d = ImageDraw.Draw(im)
        y = _bubble(im, "ai", spec.get("text", "You're absolutely right"), 520, 1.15, glow=True)
        d = ImageDraw.Draw(im)
        bx, by = 60 + 96 * 1.15, y + 10
        d.rounded_rectangle((bx, by, bx + 280, by + 120), 60, fill=AI_GREY + (255,))
        for i in range(3):
            d.ellipse((bx + 56 + i * 68, by + 44, bx + 56 + i * 68 + 32, by + 76), fill=(190, 200, 225))
    if spec.get("tag"):
        _sticker(im, spec["tag"])
    im.convert("RGB").save(dest, quality=95)
    return dest
