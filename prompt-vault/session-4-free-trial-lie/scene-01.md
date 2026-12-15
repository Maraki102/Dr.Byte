# Scene 01 - session-4-free-trial-lie

**Idea:** clip-hook 0.0-5.2 s: cold-open hook, viewer feels caught.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 01 (0.0-5.2 s) - HOOK. Emotion: "wait... me?" recognition, uneasy grin.
Dr. Byte reference image, crop to face (eyes at y 520), x 60-900, y 160-1180.
Camera: punch-in scale 1.00 -> 1.12 over 5.2 s, easeInOutSine; no other move.
0.0 s: hard cut in, red eye glow (#ff2d3a, radial 180px, blur 40px) pulses 2x (0.0, 0.6 s).
0.3 s: card slides up from y 1240 to y 1020, cubic-bezier(.2,.9,.3,1.2) 350 ms: rounded 860x160 px,
  fill #071a45 90%, 2px #ff2d3a border, text "CHARGED: €?.?? / month" (#FFFFFF, ?.?? in #FFE600, 64px).
  Question marks keep it a joke, not a real number.
3.4 s ("not the gym"): small grey dumbbell icon at x 700 y 300 gets a red strike-through, line draws
  left->right 200 ms easeOutQuad.
5.0-5.2 s: whole frame flashes #4fd8ff 15% for 4 frames (cut into Session card).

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

**Why:** Face + a bill card in the first second = hook and character at once; ?.?? keeps the number an obvious joke. Matches shot 10 for the loop.
