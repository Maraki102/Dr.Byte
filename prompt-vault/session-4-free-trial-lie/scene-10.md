# Scene 10 - session-4-free-trial-lie

**Idea:** Bridge to 'POV: You Asked an AI Therapist why You're Broke' + loop to the hook.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 10 (48.0-55.3 s) - BRIDGE + LOOP. Emotion: curiosity ("worse? show me"), then replay.
48.0 s: patient file folder slides in from right (x 1080 -> 110), easeOutCubic 400 ms, 860x620 at y 300,
  tab label "NEXT FILE" #ff2d3a, cover: Dr. Byte thumbnail-style crop of the reference (small, 300x300,
  top-left of folder) + title text "POV: You Asked an AI Therapist why You're Broke" #FFFFFF 44px.
  Do not use that video's real frames; build the card from our reference + text only.
49.6 s: red stamp "WORSE CASE" slaps on the folder, rotate -6deg, easeOutBack 200 ms.
50.8 s ("Check your bank app"): small arrow pointing to the folder bounces 2x, 300 ms each, easeOutQuad.
52.0 s: folder slides out left 300 ms easeInCubic; the shot-01 "CHARGED: €?.?? / month" card rebuilds at
  y 1020 and the reference face crop returns at shot-01 framing and scale 1.00.
55.0-55.3 s: frame matches shot 01's first frame exactly (same crop, same card, glow at start
  opacity) so the loop is seamless with "...you're paying for something you forgot exists."
Audio: soft whoosh at 48.0 and 52.0 s, no music swell at the end, room tone into the loop.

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

**Why:** Specific next file + 'worse case' gives a reason to click; the end frame matches shot 01 for a seamless replay.
