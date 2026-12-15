# Scene 09 - session-4-free-trial-lie

**Idea:** Sign-off joke bill: fifty euros, monthly, cancel anytime.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 09 (42.2-47.9 s) - BILL. Emotion: signature deadpan, the twist on the catchphrase.
42.2 s: Dr. Byte reference, bust crop x 60-900 y 300-1220, fade in 200 ms; camera slow push 1.00 -> 1.06,
  easeInOutSine, whole shot.
42.5 s: price tag (#FFE600 tag shape, black text, string to his robotic hand at x 700 y 980) swings in,
  rotate -25deg -> 0 with damped spring (3 swings, 900 ms): "€50".
44.6 s ("Monthly."): sticker "/MONTH" slaps onto the tag, scale 1.5 -> 1.0 easeOutBack 180 ms.
46.0 s ("Cancel anytime."): tiny fine print appears under the tag "(cancel button not included)",
  #4fd8ff 26px, typing 30 chars/s - clearly a joke, nobody is charged.
47.3 s: red eye glow does one slow blink, sly half-smile region gets a soft cyan rim pulse.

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

**Why:** The catchphrase with a price tag on his robotic hand; fine print keeps the €50 an obvious joke.
