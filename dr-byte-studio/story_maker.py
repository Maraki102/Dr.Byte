"""Instagram Story (9:16, 9 s) from one of the Short's clips: dark gradient, three big Anton lines popping in, yellow 'NEW REEL' sticker.
Usage: python3 story_maker.py CLIP.mp4 OUT.mp4 "LINE ONE|LINE TWO|LINE THREE" "STICKER"
Silent except one sub drop on the first line (the viewer adds music in the app); nothing is posted."""
from __future__ import annotations
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent
ANTON = HERE.parent / "my-video" / "public" / "fonts" / "Anton-Regular.ttf"
W, H = 1080, 1920
sys.path.insert(0, str(HERE))


def layer(text: str, size: int, fill, dest: Path, y: int) -> Path:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = ImageFont.truetype(str(ANTON), size)
    while f.getlength(text) > 940 and size > 60:     # always inside the frame
        size -= 6
        f = ImageFont.truetype(str(ANTON), size)
    x = (W - f.getlength(text)) / 2
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 8, y + 10), text, font=f, fill=(0, 0, 0, 200), stroke_width=10, stroke_fill=(0, 0, 0, 200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text((x, y), text, font=f, fill=fill, stroke_width=8, stroke_fill=(0, 0, 0, 255))
    im.save(dest)
    return dest


def sticker(text: str, dest: Path, y: int) -> Path:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = ImageFont.truetype(str(ANTON), 96)
    tw = int(f.getlength(text)) + 64
    st = Image.new("RGBA", (tw, 150), (255, 230, 0, 255))
    ImageDraw.Draw(st).text((32, 12), text, font=f, fill=(10, 10, 10, 255))
    st = st.rotate(-3, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(st, ((W - st.width) // 2, y))
    im.save(dest)
    return dest


def main(clip: str, out: str, lines: list[str], tag: str) -> None:
    d = Path(out).with_suffix("").parent / (Path(out).stem + "_work")
    d.mkdir(parents=True, exist_ok=True)
    layers, times = [], [0.5, 1.6, 2.8]
    y0 = 560
    for i, ln in enumerate(lines[:3]):
        layers.append(layer(ln, 210 if i != 1 else 170, (255, 230, 0, 255) if i == 2 else (255, 255, 255, 255), d / f"l{i}.png", y0 + i * 250))
    layers.append(sticker(tag, d / "tag.png", 1330))
    times.append(4.6)
    ins = ["-stream_loop", "-1", "-i", clip] + sum([["-loop", "1", "-framerate", "30", "-t", "9", "-i", str(p)] for p in layers], [])
    g = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=brightness=-0.12:contrast=1.15,"
         "zoompan=z='1.0+0.0008*on':d=1:s=1080x1920:fps=30,format=yuv420p[b]")
    last = "b"
    for i, t in enumerate(times):
        g += f";[{i + 1}:v]format=rgba,fade=t=in:st={t}:d=0.25:alpha=1[o{i}];[{last}][o{i}]overlay=0:0:eof_action=pass[v{i}]"
        last = f"v{i}"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", g, "-map", f"[{last}]", "-t", "9", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)
    # one sub drop on the first line
    from cine_sfx import ensure_sfx
    sfx = ensure_sfx()["sub_drop"]
    tmp = Path(out).with_suffix(".tmp.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-i", str(sfx), "-filter_complex",
                    "[1:a]adelay=450|450,volume=-9dB,apad[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-t", "9", str(tmp)], check=True)
    tmp.replace(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3].split("|"), sys.argv[4])
