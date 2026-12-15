# Scene 02 - session-4-free-trial-lie

**Idea:** Session 4 title card, Kevin introduced as the patient in denial.
**Target tool:** code animation (HTML/CSS, Chromium frame-by-frame, 1080x1920 @ 30 fps).
Dr. Byte = only `shorts/ref/dr-byte-reference.jpg` (pan/zoom/crop/glow, no lip sync, no redraw).

```
Shot 02 (5.3-10.2 s) - SESSION CARD. Emotion: deadpan doctor, patient already guilty.
5.3 s: title card stamps in at y 260, scale 1.3 -> 1.0, easeOutBack 300 ms: "SESSION 4" (#FFE600, 120px),
  under it "THE FREE TRIAL LIE" (#FFFFFF, 54px, letter-spacing 6px).
6.2 s: patient file card slides from left (x -900 -> 90), easeOutCubic 400 ms: 900x420 px at y 520,
  #071a45, 2px #4fd8ff border. Lines type on at 25 chars/s: "PATIENT: Kevin" / "CLAIM: 'I don't pay for
  subscriptions.'" Kevin = generic grey silhouette avatar 140px, no real face.
8.5 s: Dr. Byte reference crop (bust) peeks in at bottom-left x 60-480, y 900-1240, fade+rise 20px 300 ms,
  red eye glow pulses once as he "reads" the claim.
9.6 s: red stamp "DENIAL" rotates -8deg onto the card, scale 1.6 -> 1.0 easeOutBack 200 ms, thud.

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

**Why:** Series card builds the Session habit; the DENIAL stamp tells the joke before Kevin speaks.
