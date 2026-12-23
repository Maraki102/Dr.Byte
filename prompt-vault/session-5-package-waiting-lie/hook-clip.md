# Hook clip - session-5-package-waiting-lie

**Idea:** 3 s motion for the hook still (same letter = same still from `hook-still.md`), under "Your package is waiting. It isn't."
**Target tool:** Wan 2.2 image-to-video via `scripts/ltx_clip.py` (engine auto: Wan first, LTX fallback), 3 s, fit 1080x1920.
One continuous action, one move written as a shot term, no cuts, no text, no speech. The word "camera" is never used in the motion prompt (Wan drew a real camera into the shot, test 15.12.2026).

pick: A - a slow push into the empty box ends on the glowing phone exactly when the voice says "It isn't."; fall back to B, then C.

clip: ltx (real light spill and depth in a photoreal still beat code animation here)

## Variant A - shock: the box is empty

- **Composition:** start frame = still A, empty open box on a dark doorstep, phone glowing inside; ends tighter on the phone and inner box walls.
- **Camera / lens:** 35mm look, shallow depth of field kept from the still.
- **Lighting:** the phone screen pulses brighter once at about 1.5 s, cold cyan spill climbs the cardboard walls; faint red porch rim stays steady.
- **Camera movement:** slow push-in, steady, constant speed over 3 s.
- **Psychological hook:** the frame moves into emptiness - the eye searches the box for the parcel and finds only the notification.

```
Slow push-in toward an opened empty cardboard box on a dark doorstep at night. Inside, a smartphone lies on the bare cardboard and its screen glows cold cyan, then pulses brighter once, the light spilling up the inner walls. A faint red porch glow stays steady behind. The box, its flaps and the doorstep stay still and solid. Photoreal, fine film grain, shallow depth of field.
```

**Negative prompt:**
```
camera, camera rig, tripod, person, hands, face, readable text, letters, numbers, logos, brand marks, flicker, strobing, morphing box, warping cardboard, extra objects appearing, cuts, scene change, cartoon, 3D render, fast motion, shaky handheld
```

## Variant B - curiosity: the thumb above the link

- **Composition:** start frame = still B, thumb hovering above a glowing blue button; ends with the thumb even closer, still not touching.
- **Camera / lens:** 85mm macro look, razor-thin focus on the gap.
- **Lighting:** the button's red edge glow slowly intensifies on the thumbnail; cyan screen light steady.
- **Camera movement:** very slow push-in, macro, constant speed.
- **Psychological hook:** the thumb creeps down and stops a hair above the link - unresolved tension makes the viewer stay for the answer.

```
Very slow push-in, macro. A thumb hovers above a glowing blue button on a smartphone screen at night, then slowly lowers and stops a hair above it without touching. A thin red glow on the button's edge brightens on the thumbnail. The blurred message above stays unreadable. The hand, the phone and the screen layout stay still and solid. Photoreal, near-black room, cold cyan light.
```

**Negative prompt:**
```
camera, camera rig, tripod, thumb touching the screen, tapping, extra fingers, deformed hand, fused fingers, morphing hand, readable text, letters, numbers, logos, app icons, face, flicker, strobing, cuts, scene change, cartoon, 3D render, fast motion, shaky handheld
```

## Variant C - recognition: the notification in bed

- **Composition:** start frame = still C, first-person hands holding the phone in bed, parcel banner at the top of the screen.
- **Camera / lens:** 28mm look, focus stays on the banner.
- **Lighting:** the banner glows brighter as it settles; the cool screen light grows on the fingers; warm lamp fill unchanged.
- **Camera movement:** static shot.
- **Psychological hook:** the familiar half-asleep moment plays in real time - the viewer recognises their own hands.

```
Static shot. At night in bed, two hands hold a smartphone under a crumpled duvet. The notification banner with a small parcel pictogram glows brighter at the top of the screen, and the hands tilt the phone slightly closer. Cool blue screen light grows on the fingers while a faint warm lamp glow stays far away. The banner text stays a soft blur. Hands and duvet stay solid. Photoreal.
```

**Negative prompt:**
```
camera, camera rig, tripod, face, extra fingers, deformed hands, fused fingers, morphing hands, readable text, letters, numbers, logos, brand marks, app icons, flicker, strobing, cuts, scene change, cartoon, 3D render, fast motion, shaky handheld, daylight
```

**Settings:** `python3 scripts/ltx_clip.py --image videos/session-5-package-waiting-lie/hook.png --prompt "<variant prompt>" --negative "<variant negative prompt>" --seconds 3 --fit 1080x1920 --seed 42 --out videos/session-5-package-waiting-lie/clips/hook.mp4` (use the still of the same letter). Audio in the edit: room tone + one soft notification-style "ping" at 0.0 s, whoosh into the scan; no music with lyrics.

**Why:** Each clip has one move and one change of light, so Wan has little to invent and nothing to morph.
"Camera" appears only in the negatives, never as a subject; the move is written as a shot term.
Box, hands and phone are told to stay still, which protects the photoreal look for the first 3 s.
