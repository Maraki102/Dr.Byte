#!/usr/bin/env python3
"""Cinema sound layers, pure numpy synthesis (0 EUR, no downloads, no licence) -> dr-byte-studio/assets/sfx/

    python3 dr-byte-studio/cine_sfx.py        (shorts_factory.py calls ensure_sfx() itself)

dark_drone.wav   60 s dark-thriller ambient drone (sub tones, slow beating, breathy noise bed), seamless loop
sub_drop.wav     2.6 s sub-bass impact, 60 Hz falling to 30 Hz, with a short low thump and a soft noise tail
soft_whoosh.wav  1.1 s low, soft whoosh (filtered noise with a slow swell and a falling centre)
Files are deterministic (fixed seeds) and rebuilt when missing.
"""
from __future__ import annotations

import wave
from pathlib import Path

import numpy as np

SR = 44100
DIR = Path(__file__).resolve().parent / "assets" / "sfx"


def _write(path: Path, x: np.ndarray) -> None:
    x = x / (np.abs(x).max() or 1) * 0.89
    pcm = (x * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    f = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1 / SR)
    f *= 1 / (1 + (freqs / cutoff) ** 4)
    return np.fft.irfft(f, len(x))


def drone(seconds: int = 60) -> np.ndarray:
    n = SR * seconds
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    x = np.zeros(n)
    for f, a, lfo in [(36.7, 1.0, 0.05), (55.0, 0.7, 0.07), (55.4, 0.6, 0.06), (82.4, 0.35, 0.04), (110.3, 0.18, 0.09)]:
        f = round(f * seconds) / seconds   # whole cycles per loop -> seamless
        lfo = round(lfo * seconds) / seconds
        x += a * np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * lfo * t) * 2.0) * (0.75 + 0.25 * np.sin(2 * np.pi * lfo * t + f))
    noise = _lowpass(rng.normal(0, 1, n), 380)
    swell = 0.5 + 0.5 * np.sin(2 * np.pi * (3 / seconds) * t)
    x += noise * 0.9 * swell * (np.abs(x).max() / (np.abs(noise).max() or 1)) * 0.35
    return x


def sub_drop() -> np.ndarray:
    n = int(SR * 2.6)
    t = np.arange(n) / SR
    f = 30 + 30 * np.exp(-t * 2.2)                      # 60 Hz sliding to 30 Hz
    phase = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(phase) * np.exp(-t * 1.25)
    x[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))   # no click at the start
    thump = _lowpass(np.random.default_rng(3).normal(0, 1, n), 140) * np.exp(-t * 14) * 3.0
    tail = _lowpass(np.random.default_rng(4).normal(0, 1, n), 220) * np.exp(-t * 2.4) * 0.35
    return x + thump + tail


def soft_whoosh() -> np.ndarray:
    n = int(SR * 1.1)
    t = np.arange(n) / SR
    noise = np.random.default_rng(5).normal(0, 1, n)
    out = np.zeros(n)
    for c, w in [(180, 1.0), (420, 0.7), (900, 0.35)]:   # soft, low: nothing above ~1 kHz
        out += w * _lowpass(noise, c)
    env = np.sin(np.pi * np.clip(t / 1.1, 0, 1)) ** 2.2
    return out * env


def ensure_sfx() -> dict[str, Path]:
    DIR.mkdir(parents=True, exist_ok=True)
    files = {"dark_drone": DIR / "dark_drone.wav", "sub_drop": DIR / "sub_drop.wav", "soft_whoosh": DIR / "soft_whoosh.wav"}
    makers = {"dark_drone": drone, "sub_drop": sub_drop, "soft_whoosh": soft_whoosh}
    for k, p in files.items():
        if not p.exists():
            _write(p, makers[k]())
    return files


if __name__ == "__main__":
    for k, p in ensure_sfx().items():
        print(k, p, f"{p.stat().st_size / 1e6:.1f} MB")
