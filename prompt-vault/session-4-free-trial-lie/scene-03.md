# Scene 03 - session-4-free-trial-lie

**Idea:** Symptom one: the forgotten free trial from March.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 03 (10.3-15.4 s) - SYMPTOM 1. Emotion: laugh of recognition.
10.3 s: label "SYMPTOM 1" (#ff2d3a, 44px) at x 90 y 220, wipe-in left->right 250 ms easeOutQuad.
10.6 s: generic phone-calendar card 760x760 px centred at x 490 y 760 (#071a45, radius 40, #4fd8ff
  1px border). Month header "MARCH" with day 1 circled in #FFE600: "FREE TRIAL STARTS".
11.8 s: sticky note (#FFE600, black handwritten-style text) drops onto card at x 520 y 560, rotate 4deg,
  easeOutBounce 400 ms: "cancel tomorrow".
13.0 s: month header flips (rotateX 90deg each, 120 ms per flip, easeInOutQuad) MARCH -> APRIL -> ... ->
  DECEMBER, sticky note stays, curls slightly at the corner.
15.0 s: sticky note text grows a tiny red "(lol)" subscript. Camera: locked-off.

Canvas 1080x1920, 30 fps. BG #020611 with radial #071a45 centre glow + blueprint grid 60px, #4fd8ff at 6% opacity, slow drift 4px/s. Keep y 1250-1450 calm (burned captions), nothing key below y 1536 or right of x 918. Font: heavy sans, white #FFFFFF, highlight #FFE600, alerts #ff2d3a.
Audio: room tone; whoosh on the cut, soft pop on card/text pop-ins; never over the words.
```

**Negative:** real brand names/logos/app icons, real bank names, real people, other creators' characters or looks, redrawing or distorting Dr. Byte's face (only pan/zoom/crop/glow the reference), fake mouth movement, text in the caption band y 1250-1450, key info in bottom 20% or right 15%, numbers that read as real stats, jittery easing, more than one camera move per shot.

**Settings:** 1080x1920, 30 fps, duration per timestamps above, no seed.

**Why:** The month flip shows months passing without words; the sticky note is the whole symptom.
