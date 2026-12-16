# Pixabay audio library (copyright-safe music and SFX)

Only tracks downloaded by Maria from pixabay.com/music or pixabay.com/sound-effects (Pixabay Content License).
Put the file in `music/` or `sfx/` and add one entry to `credits.json`:

    {"music/night-scan.mp3": {"url": "https://pixabay.com/music/...", "author": "<name>", "moods": ["dark", "tension"]}}

`scripts/pixabay_audio.py pick --kind music --mood "dark"` picks from here (only entries with a pixabay.com url).
Empty library = `scripts/audio_mix.py` uses its own generated bed. Never music from anywhere else.
Pixabay has no open audio API (16.12.2026: 403); `scripts/pixabay_audio.py check` tests it again.
