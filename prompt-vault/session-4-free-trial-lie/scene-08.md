# Scene 08 - session-4-free-trial-lie

**Idea:** Twist: the cloud storage holding one photo, the free trial receipt.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 08 (35.8-42.1 s) - TWIST. Emotion: second laugh, bigger than the first ("worse than I thought").
35.8 s: generic cloud-storage window 860x900 at x 110 y 260 (#071a45, header "MY CLOUD" #4fd8ff,
  invented cloud icon). Storage bar "PLAN: 2 TB / USED: 1 photo" fills 0 -> 0.01% easeOutQuad 600 ms.
37.5 s: one lonely photo tile 260x260 sits in an empty grid of 30 dashed slots.
Camera: single push-in on the tile, scale 1.0 -> 2.4 over 39.0-41.0 s, easeInOutCubic.
40.2 s: tile resolves: a crumpled paper receipt "FREE TRIAL - €0.00 - CANCEL ANYTIME" in black on
  off-white #f2efe6 (only off-palette colour, it's paper).
41.4 s: red ring (#ff2d3a, 6px) draws around "CANCEL ANYTIME", stroke-dashoffset 400 ms easeOutQuad.

Canvas 1080x1920, 30 fps. BG #020611 with radial #071a45 centre glow + blueprint grid 60px, #4fd8ff at 6% opacity, slow drift 4px/s. Keep y 1250-1450 calm (burned captions), nothing key below y 1536 or right of x 918. Font: heavy sans, white #FFFFFF, highlight #FFE600, alerts #ff2d3a.
Audio: room tone; whoosh on the cut, soft pop on card/text pop-ins; never over the words.
```

**Negative:** real brand names/logos/app icons, real bank names, real people, other creators' characters or looks, redrawing or distorting Dr. Byte's face (only pan/zoom/crop/glow the reference), fake mouth movement, text in the caption band y 1250-1450, key info in bottom 20% or right 15%, numbers that read as real stats, jittery easing, more than one camera move per shot.

**Settings:** 1080x1920, 30 fps, duration per timestamps above, no seed.

**Why:** One photo in a huge empty cloud is the twist; the push-in reveals the receipt as the last joke.
