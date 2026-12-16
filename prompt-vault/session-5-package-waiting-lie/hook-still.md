# Hook still - session-5-package-waiting-lie

**Idea:** 0.0-3.0 s hook under the line "Your package is waiting. It isn't." - fake delivery text asking a small fee.
**Target tool:** FLUX.1-schnell via `scripts/flux_image.py` (768x1344 -> 1080x1920), photoreal, no Dr. Byte, no text, no logos.
**Story beat:** the viewer must feel "that text is on MY phone right now" in the first second.
FLUX has no negative field: each prompt ends with its avoid line; the same list is repeated as a separate block.

pick: A - the empty box is the hook line made visible ("It isn't"), readable in under a second at phone size; fall back to B, then C.

## Variant A - shock: the box is empty

- **Composition:** 9:16, high three-quarter view of an opened, empty cardboard box on a dark doorstep, box in the middle third; a smartphone lies inside on the bare cardboard floor, screen glowing; top 20% and bottom 25% dark and calm (safe zones for captions).
- **Camera / lens:** static, 35mm, f/2.0, focus on the phone screen, box flaps slightly soft.
- **Lighting:** the phone screen is the only key light (cold cyan, about 6500K) spilling up the inner cardboard walls; faint red rim from a distant porch light behind; deep navy night, contrast about 8:1.
- **Camera movement:** static, 35mm.
- **Psychological hook:** an open box with nothing in it but the notification that promised it - the joke and the warning land before a word is read.

```
Photoreal night photo, high three-quarter view of an opened empty cardboard box on a dark doorstep, a smartphone lying inside on the bare cardboard floor, its screen glowing cold cyan and lighting the inner walls, faint red rim light from a distant porch lamp, deep navy shadows, 35mm lens, f/2.0, shallow depth of field, fine film grain, vertical 9:16. Avoid: readable text, letters, numbers, logos, brand marks, people, faces, watermark, extra objects.
```

**Negative prompt:**
```
readable text, letters, numbers, prices, logos, carrier brand colours, brand marks, app icons, people, faces, hands, watermark, cartoon, 3D render, extra boxes, clutter, blown-out highlights
```

## Variant B - curiosity: the thumb above the link

- **Composition:** 9:16, extreme close-up of a thumb hovering a few millimetres above a glowing blue button on a phone screen, thumb tip on the upper-third line; the message bubble above it blurred and unreadable with a tiny parcel pictogram; dark lap and sofa fabric in soft background.
- **Camera / lens:** static, 85mm macro, f/2.8, focus on the gap between thumb and button.
- **Lighting:** screen glow as key (cyan-blue, cold) on the thumb's underside; a thin red warning glow from the button's edge reflecting on the nail; room nearly black, contrast about 10:1.
- **Camera movement:** static, 85mm macro.
- **Psychological hook:** the frozen moment before the tap - the viewer wants to know if the thumb goes down, and has done that exact move.

```
Photoreal extreme close-up at night, a thumb hovering a few millimetres above a glowing blue button on a smartphone screen, the message bubble above blurred and unreadable with a tiny parcel pictogram, thin red glow on the thumbnail edge, cold cyan screen light, near-black room, 85mm macro lens, f/2.8, razor-thin focus on the gap, vertical 9:16. Avoid: readable text, numbers, logos, extra fingers, watermark.
```

**Negative prompt:**
```
readable text, letters, numbers, prices, logos, brand marks, app icons, extra fingers, deformed hand, fused fingers, long nails, face, watermark, cartoon, 3D render, bright room, daylight
```

## Variant C - recognition: the notification in bed

- **Composition:** 9:16, first-person view down at two hands holding a phone in bed under a duvet; a notification banner with a small parcel pictogram at the top of the screen, its text a soft blur; phone in the middle third, duvet folds in the dark lower frame.
- **Camera / lens:** static, 28mm, f/1.8, focus on the banner.
- **Lighting:** phone screen as the only key light (cool blue) on fingers and duvet; faint warm bedside lamp far off-frame as a 1:6 fill; deep navy shadows.
- **Camera movement:** static, 28mm.
- **Psychological hook:** everyone has read a "parcel" banner in bed half asleep - pure "that's me" recognition.

```
Photoreal first-person view at night, two hands holding a smartphone in bed under a crumpled duvet, a notification banner with a small parcel pictogram glowing at the top of the screen, its text a soft unreadable blur, cool blue screen light on fingers, faint warm lamp glow far away, deep navy shadows, 28mm lens, f/1.8, vertical 9:16. Avoid: readable text, numbers, logos, faces, extra fingers, watermark.
```

**Negative prompt:**
```
readable text, letters, numbers, prices, logos, brand marks, app icons, faces, extra fingers, deformed hands, fused fingers, watermark, cartoon, 3D render, daylight, bright bedroom
```

**Settings:** `python3 scripts/flux_image.py --prompt "<variant prompt>" --size 768x1344 --upscale 1080x1920 --seed 42 --out videos/session-5-package-waiting-lie/hook.png` (variants B/C: same command, same seed; change seed only if a result fails the look check).

**Why:** One object tells the lie in each frame (empty box / thumb before the tap / banner in bed), no text needed.
Dark top and bottom keep the caption band free; cold cyan with a small red accent matches the house palette.
No carrier, no logo, no person's face: nothing that names or shows a real company or victim.
