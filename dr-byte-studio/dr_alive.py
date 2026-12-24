#!/usr/bin/env python3
"""Dr. Byte alive (0 EUR, no GPU): animates the background-free cut-out of the character with code.

    python3 dr-byte-studio/dr_alive.py --png dr_cine.png --voice voice.mp3 --seconds 28 --out dr

Writes <out>_color.mp4 and <out>_alpha.mp4 (a colour video and its matte; the film pipeline joins them with ffmpeg's alphamerge).
What moves, all driven by the real voice:
  * jaw / lower face opens and closes with the loudness of the voice (audio-reactive "talking", not phoneme lip sync)
  * breathing, a slow bob, a slight lean toward the camera when he stresses a word
  * hair waves gently, small electric sparks flicker around it
  * the red cybernetic eye pulses brighter with the voice
Character lock: only the approved reference image is used, nothing is redrawn.
"""
from __future__ import annotations

import argparse
import math
import random
import subprocess
from pathlib import Path

import cv2
import numpy as np

FPS = 30
REF = 1290.0  # the cut-out was made at 1290 px; all anchor points below are given in that space


def voice_envelope(voice: Path, seconds: float, fps: int = FPS) -> np.ndarray:
    """Loudness per video frame, 0..1, fast attack and slower release (looks like a natural jaw)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(voice), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    n = int(seconds * fps)
    hop = 16000 // fps
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(x) else 0.0 for i in range(n)])
    ref = np.percentile(rms[rms > 0.004], 90) if (rms > 0.004).any() else 1.0
    env = np.clip(rms / max(ref, 1e-4), 0, 1.2)
    out, cur = np.zeros(n, dtype=np.float32), 0.0
    for i, v in enumerate(env):
        cur = cur + (v - cur) * (0.75 if v > cur else 0.28)
        out[i] = cur
    return out


def smooth(t: float, a: float, b: float) -> float:
    u = min(max((t - a) / (b - a), 0.0), 1.0)
    return u * u * (3 - 2 * u)


def build_maps(size: int):
    s = size / REF
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    ox, oy = xx / s, yy / s                                   # coordinates in the 1290 px space
    jaw_x = np.exp(-(((ox - 725) / 200.0) ** 2))
    jaw_y = np.array([smooth(v, 690, 770) * (1 - smooth(v, 900, 1060)) for v in range(int(REF) + 1)], dtype=np.float32)
    jaw = jaw_x * jaw_y[np.clip(oy.astype(int), 0, int(REF))]
    hair = np.clip((470 - oy) / 300.0, 0, 1) * np.clip(1 - (oy - 470) / 80.0, 0, 1) * (np.abs(ox - 640) > 190)
    hair = np.maximum(hair, np.clip((420 - oy) / 420.0, 0, 1) ** 1.4)
    eye = np.exp(-(((ox - 710) / 78.0) ** 2 + ((oy - 465) / 78.0) ** 2))
    return xx, yy, ox, oy, jaw.astype(np.float32), hair.astype(np.float32), eye.astype(np.float32), s


def edge_points(alpha: np.ndarray, s: float, limit_y: float = 0.45):
    """Points on the hair outline (upper part) where sparks can start."""
    a = (alpha > 128).astype(np.uint8)
    er = cv2.erode(a, np.ones((3, 3), np.uint8))
    edge = (a - er) > 0
    ys, xs = np.nonzero(edge)
    keep = ys < alpha.shape[0] * limit_y
    return list(zip(xs[keep].tolist(), ys[keep].tolist()))


def sparks_layer(size: int, pts, rng: random.Random, strength: float) -> np.ndarray:
    lay = np.zeros((size, size, 4), np.float32)
    if not pts:
        return lay
    for _ in range(rng.choice([0, 1, 1, 2]) if strength < 0.6 else rng.choice([1, 2, 2, 3])):
        x, y = rng.choice(pts)
        ang = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)   # mostly upward / outward
        poly = [(x, y)]
        for _ in range(rng.randint(4, 7)):
            ang += rng.uniform(-0.9, 0.9)
            ln = rng.uniform(9, 20) * size / 780
            x, y = x + math.cos(ang) * ln, y + math.sin(ang) * ln
            poly.append((x, y))
        pts_i = np.array(poly, np.int32).reshape(-1, 1, 2)
        cv2.polylines(lay, [pts_i], False, (255, 235, 215, 255), 2, cv2.LINE_AA)
    return lay


def render(png: Path, voice: Path, seconds: float, out: Path, size: int | None = None, seed: int = 7) -> tuple[Path, Path]:
    base = cv2.imread(str(png), cv2.IMREAD_UNCHANGED)           # BGRA
    if base is None or base.shape[2] != 4:
        raise RuntimeError(f"{png} is not an RGBA png")
    size = size or base.shape[1]
    if base.shape[1] != size:
        base = cv2.resize(base, (size, size), interpolation=cv2.INTER_AREA)
    pad = int(size * 0.08)                                        # room for sparks and the lean
    canvas = size + 2 * pad
    xx, yy, ox, oy, jaw, hair, eye, s = build_maps(size)
    env = voice_envelope(voice, seconds)
    n = len(env)
    pts = edge_points(base[..., 3], s)
    rng = random.Random(seed)
    base_f = base.astype(np.float32)
    prem = base_f.copy()
    prem[..., :3] *= (prem[..., 3:4] / 255.0)                     # premultiplied for clean edges when warping
    spark_state = np.zeros((size, size, 4), np.float32)

    def pipe(path: Path, pix_in: str, pix_out: str):
        return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", pix_in, "-s", f"{canvas}x{canvas}",
                                 "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
                                 "-pix_fmt", pix_out, str(path)], stdin=subprocess.PIPE)
    pc = pipe(Path(f"{out}_color.mp4"), "bgr24", "yuv420p")
    pa = pipe(Path(f"{out}_alpha.mp4"), "gray", "yuv420p")
    for i in range(n):
        t = i / FPS
        a = float(env[i])
        # --- warp field: jaw opens with the voice, hair waves
        d = (a - 0.30) * 46 * s * REF / 1290.0
        mx = xx + hair * np.sin(oy / 38.0 + t * 2.6) * (3.2 * s + 2.5 * s * a)
        my = yy - jaw * d + hair * np.cos(ox / 45.0 + t * 2.1) * 1.6 * s
        w = cv2.remap(prem, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        # --- global motion: breathing, bob, a lean toward the camera on stressed words
        breathe = 1.0 + 0.010 * math.sin(t * 2.2) + 0.020 * a
        ang = 1.1 * math.sin(t * 0.9) + 0.9 * a * math.sin(t * 5.0)
        tx = pad + 7 * math.sin(t * 1.3)
        ty = pad + 9 * math.sin(t * 1.7) - 10 * a
        M = cv2.getRotationMatrix2D((size * 0.62, size * 1.0), ang, breathe)
        M[0, 2] += tx
        M[1, 2] += ty
        frame = cv2.warpAffine(w, M, (canvas, canvas), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        # --- the red eye pulses with the voice
        e = cv2.warpAffine(eye, M, (canvas, canvas), flags=cv2.INTER_LINEAR)
        frame[..., 2] = np.clip(frame[..., 2] * (1 + e * (0.10 + 0.28 * a)), 0, 255)
        frame[..., 1] = np.clip(frame[..., 1] * (1 + e * 0.10 * a), 0, 255)
        # --- electric sparks flicker around the hair (new arcs every 2nd frame, previous ones fade)
        spark_state *= 0.35
        if i % 2 == 0:
            spark_state = np.maximum(spark_state, sparks_layer(size, pts, rng, a))
        sp = cv2.warpAffine(spark_state, M, (canvas, canvas), flags=cv2.INTER_LINEAR)
        sg = cv2.GaussianBlur(sp, (0, 0), 2.2)
        sa = np.clip(np.maximum(sp[..., 3], sg[..., 3] * 1.4), 0, 255)
        rgb_p, al = frame[..., :3], frame[..., 3]
        add = sp[..., :3] * (sp[..., 3:4] / 255.0) + sg[..., :3] * 0.6 * (sg[..., 3:4] / 255.0)
        rgb_p = np.clip(rgb_p + add, 0, 255)
        al = np.maximum(al, sa)
        straight = np.clip(rgb_p / np.maximum(al[..., None] / 255.0, 1e-3), 0, 255)
        pc.stdin.write(straight.astype(np.uint8).tobytes())
        pa.stdin.write(np.clip(al, 0, 255).astype(np.uint8).tobytes())
    for p in (pc, pa):
        p.stdin.close()
        p.wait()
    return Path(f"{out}_color.mp4"), Path(f"{out}_alpha.mp4")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--png", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--seconds", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int)
    a = ap.parse_args()
    c, al = render(Path(a.png), Path(a.voice), a.seconds, Path(a.out), a.size)
    print(c, al)


if __name__ == "__main__":
    main()
