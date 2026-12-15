# Scene 06 - session-4-free-trial-lie

**Idea:** Running diagnosis: the red-eye scan.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 06 (27.0-29.0 s) - SCAN. Emotion: suspense, a beat of silence before the verdict.
27.0 s: cut to Dr. Byte reference crop tight on the red eye (eye at x 600 y 640), scale 1.4.
Camera: one fast push 1.4 -> 1.6, easeInExpo over 2 s.
27.1 s: red eye glow #ff2d3a intensifies (radial 260px, opacity .6 -> 1, 300 ms easeOutQuad); a horizontal
  scan line (4px #ff2d3a, 30px glow) sweeps y 200 -> 1220 and back, 700 ms each, easeInOutSine.
27.4 s: text "RUNNING DIAGNOSIS..." at y 230, #ff2d3a 52px, dots appear one by one every 200 ms.
28.6 s: whole frame dims to 40% except the eye, 2 frames of red flash at 28.9 s.
Audio cue: one scan beep at 27.1 s, second higher beep at 28.9 s; room tone only otherwise.

Canvas 1080x1920, 30 fps. BG #020611 with radial #071a45 centre glow + blueprint grid 60px, #4fd8ff at 6% opacity, slow drift 4px/s. Keep y 1250-1450 calm (burned captions), nothing key below y 1536 or right of x 918. Font: heavy sans, white #FFFFFF, highlight #FFE600, alerts #ff2d3a.
Dr. Byte (character lock, from the reference image, unchanged):
Dr. Byte, a stylised 3D animated cartoon scientist-doctor in a high-end animated-feature look: wild
electrified grey-white hair with small blue sparks, thick grey beard, black rectangular glasses sitting
crooked, a glowing red cybernetic monocle-eye over his left eye (viewer's right), one human eye wide and
amused, a sly half-smile, white lab coat with a stethoscope, dark tie with a pattern of 0s and 1s,
"Dr. Byte" written on the coat pocket, a chrome robotic right hand holding a glowing blue pen.
Same face and proportions as the reference image.

Audio: room tone; whoosh on the cut, soft pop on card/text pop-ins; never over the words.
```

**Negative:** real brand names/logos/app icons, real bank names, real people, other creators' characters or looks, redrawing or distorting Dr. Byte's face (only pan/zoom/crop/glow the reference), fake mouth movement, text in the caption band y 1250-1450, key info in bottom 20% or right 15%, numbers that read as real stats, jittery easing, more than one camera move per shot.

**Settings:** 1080x1920, 30 fps, duration per timestamps above, no seed.

**Why:** The red eye is the series signature; one push + beep makes a 2 s suspense beat before the verdict.
