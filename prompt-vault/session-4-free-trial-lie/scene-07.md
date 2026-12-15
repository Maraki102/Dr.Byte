# Scene 07 - session-4-free-trial-lie

**Idea:** Diagnosis: subscription amnesia.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 07 (29.1-35.7 s) - DIAGNOSIS. Emotion: deadpan verdict, viewer nods.
29.1 s: diagnosis plate slams in at y 240, scale 1.2 -> 1.0 easeOutBack 250 ms: 900x260 px #071a45,
  4px #ff2d3a border, "DIAGNOSIS" (#ff2d3a 40px) / "SUBSCRIPTION AMNESIA" (#FFE600 72px, two lines).
31.0 s ("Your bank remembers everything."): left half x 90-470, y 620-1180: generic "BANK" card with a
  long ledger of rows writing in fast, 12 rows/s, linear, #4fd8ff text.
33.4 s ("You remember nothing."): right half x 510-900: a brain outline icon with an empty speech bubble
  "...", fades in 300 ms easeOutQuad; bubble gives a tiny shrug wobble (rotate +-3deg, 2 cycles).
Dr. Byte not on screen; camera locked-off.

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

**Why:** Split screen (bank vs brain) turns the line into a picture; the diagnosis plate stays readable above the captions.
