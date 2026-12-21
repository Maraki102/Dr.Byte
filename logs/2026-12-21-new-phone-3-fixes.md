# 2026-12-21 new-phone-3-fixes (Remotion template test Short)

- Remotion 4.0.548 installed in `my-video/` (existing scaffold); template `DrByteShort` in `my-video/src/short/`.
- Voice: edge-tts Brian +15% -6Hz, pauses cut (0.10 s max gap), 61 words, 19.7 s. ElevenLabs path coded, untested (no key in env).
- B-roll: Pixabay 4K via `scripts/broll.py`; 3 of 12 shots are designed cards, 1 is Dr. Byte's picture.
  Pixabay results for "keys", "gps map" and "padlock dark" were off-topic (bananas, steering wheel, sunny love-locks) -> cards instead.
- Render: `scripts/remotion_short.py` (about 2 min for 20 s with the local Chromium), then `scripts/audio_mix.py`: -14.7 LUFS.
- SFX are generated locally (whoosh on every cut, pop on every label): Pixabay has no sound-effect API.
- Not done: AI hook shot (FLUX/Wan), lip sync, social pack, upload. Nothing uploaded or published.
