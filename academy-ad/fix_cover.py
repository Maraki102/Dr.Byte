"""Redraws the text of public/book-cover.webp so it follows the book's perspective.
Usage: python3 fix_cover.py <old-cover.webp> <out.webp>
The old cover is the ORIGINAL one (flat text drawn on a tilted book is erased first)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
im = Image.open(SRC).convert('RGBA')
a = np.array(im).astype(float)
rgb = a[:, :, :3]
H_, W_ = rgb.shape[:2]

# 1) frame corners from the gold line
gold = (rgb[:, :, 0] > 110) & (rgb[:, :, 0] - rgb[:, :, 2] > 40) & (rgb[:, :, 1] > 85)
def fit(pts):
    x, y = np.array(pts, float).T
    return np.polyfit(x, y, 1)
top = fit([(x, np.where(gold[:200, x])[0].min()) for x in range(100, 450, 10) if gold[:200, x].any()])
bot = fit([(x, 600 + np.where(gold[600:, x])[0].max()) for x in range(100, 450, 10) if gold[600:, x].any()])
# the left line is dimmer: take its brightest pixel in the left band
left = fit([(y, int(np.argmax(rgb[y, 5:80, 0])) + 5) for y in range(120, 700, 10)])  # x = f(y)
right = fit([(y, np.where(gold[y, 380:520])[0].max() + 380) for y in range(120, 700, 10) if gold[y, 380:520].any()])
def corner(h, v):  # h: y = a x + b ; v: x = c y + d
    (a1, b1), (c1, d1) = h, v
    # x = c y + d ; y = a x + b  ->  x = c (a x + b) + d
    x = (c1 * b1 + d1) / (1 - c1 * a1); y = a1 * x + b1
    return (x, y)
TL, TR, BR, BL = corner(top, left), corner(top, right), corner(bot, right), corner(bot, left)
print('corners', TL, TR, BR, BL)

def homography(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    h = np.linalg.solve(np.array(A, float), np.array(dst, float).reshape(-1))
    return np.append(h, 1).reshape(3, 3)

FW, FH = 470, 724           # flat cover size (frame area)
S = 3                       # supersampling
flat = [(0, 0), (FW, 0), (FW, FH), (0, FH)]
Hm = homography(flat, [TL, TR, BR, BL])  # flat -> image
Hinv = np.linalg.inv(Hm)

# 2) erase the old (flat) text: fill each marked pixel from the dark background left and right of it
lum = rgb.mean(axis=2)
zones = [(66, 104, 120, 420), (548, 652, 80, 470), (655, 684, 160, 340), (708, 746, 130, 370)]
mask = np.zeros((H_, W_), bool)
for y0, y1, x0, x1 in zones:
    z = lum[y0:y1, x0:x1]; m = z > 55
    mask[y0:y1, x0:x1] |= m
def dilate(m, n):
    for _ in range(n):
        p = m.copy()
        p[1:] |= m[:-1]; p[:-1] |= m[1:]; p[:, 1:] |= m[:, :-1]; p[:, :-1] |= m[:, 1:]
        m = p
    return m
mask = dilate(mask, 4)
out = rgb.copy()
for y in np.where(mask.any(axis=1))[0]:
    xs = np.where(mask[y])[0]
    # group into runs
    runs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
    for r in runs:
        l, rr = r[0] - 1, r[-1] + 1
        for c in range(3):
            out[y, r, c] = np.linspace(out[y, l, c], out[y, rr, c], len(r) + 2)[1:-1]
clean = Image.fromarray(np.dstack([out, a[:, :, 3]]).astype(np.uint8), 'RGBA')

# 3) draw the new text flat, then warp it with the same perspective as the cover
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
layer = Image.new('RGBA', (FW * S, FH * S), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
CREAM, GOLD = (240, 228, 200, 255), (216, 180, 106, 255)

def centred(text, font_path, size, y, color, track=0):
    f = ImageFont.truetype(font_path, size * S)
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + track * S * (len(text) - 1)
    x = (FW * S - total) / 2
    for ch, w in zip(text, widths):
        d.text((x, y * S), ch, font=f, fill=color); x += w + track * S

# flat positions come from where the old text sat on the book (inverse of the homography)
def flat_y(img_x, img_y):
    u, v, w = Hinv @ np.array([img_x, img_y, 1.0]); return v / w
centred("COCKTAIL RECIPE BOOK", FR, 15, flat_y(268, 80) , GOLD, track=3)
centred("Clement's", FB, 50, flat_y(270, 560), CREAM)
centred("Bartender's Bible", FB, 36, flat_y(270, 612), GOLD)
centred("300 COCKTAILS", FR, 13, flat_y(250, 662), GOLD, track=2.6)
centred("DE · IT · EN · EL · RU", FR, 13, flat_y(250, 724), GOLD, track=3.2)

# PIL wants the map from output pixel to source pixel
# image*S -> flat*S
Ss = np.diag([S, S, 1.0])
back = np.linalg.inv(Ss @ Hm @ np.linalg.inv(Ss))  # image*S -> flat*S
back = back / back[2, 2]
warped = layer.transform((W_ * S, H_ * S), Image.PERSPECTIVE, tuple(back.reshape(-1)[:8]), Image.BICUBIC)
warped = warped.resize((W_, H_), Image.LANCZOS)
res = Image.alpha_composite(clean, warped)
res.save(OUT, quality=90)
print('saved', OUT)
