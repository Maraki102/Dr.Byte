# Thumbnail scene - session-5-package-waiting-lie

**Idea:** background picture behind the 16:9 cover of "Dr. Byte's Session 5: The 'Package Waiting' Lie!".
**Target tool:** FLUX.1-schnell via `scripts/flux_image.py` (1344x768 -> 1920x1080), then `scripts/thumbnail.py --image` (Dr. Byte cutout from the reference, layout right).
Left 55% stays empty and dark for the text; the subject sits at about 55-75% width; the far right 25% falls off to dark because Dr. Byte is placed there. No Dr. Byte, no text, no logos in the scene.

pick: B - a parcel hanging on a fishing hook reads "bait" instantly at phone size and is the most distinct from other delivery-scam covers; fall back to A (it repeats the hook still, also strong), then C.

## Variant A - shock: the box is empty

- **Composition:** 16:9, opened empty cardboard box on a doorstep centred at about 63% width, lower half of the frame; phone glowing inside; left 55% only dark wall and night, no detail; far right fades to black.
- **Camera / lens:** static, 50mm, f/2.2, eye-level slightly above the box.
- **Lighting:** phone screen as key (cyan, cold) inside the box; thin red rim on the box edges from a lamp off-frame right; navy darkness, contrast about 8:1.
- **Camera movement:** static, 50mm.
- **Psychological hook:** an empty box under "Your package *isn't* waiting" - picture and text say the same thing in one glance.

```
Photoreal night photo, wide 16:9, an opened empty cardboard box on a doorstep placed right of centre, a smartphone lying inside glowing cold cyan and lighting the inner walls, thin red rim light on the box edges, the whole left half plain dark navy wall with no detail, far right fading to black, 50mm lens, f/2.2, soft film grain. Avoid: readable text, numbers, logos, people, faces, watermark.
```

**Negative prompt:**
```
readable text, letters, numbers, prices, logos, carrier brand colours, brand marks, app icons, people, faces, hands, watermark, objects in the left half, bright background, clutter, cartoon, 3D render
```

## Variant B - curiosity: the parcel is bait

- **Composition:** 16:9, a small cardboard parcel hanging from a thin fishing line on a steel hook, centred at about 62% width, upper-middle height; line runs up out of frame; left 55% empty deep navy gradient; far right black.
- **Camera / lens:** static, 85mm, f/2.0, parcel and hook sharp, background smooth.
- **Lighting:** hard cyan key from upper left on the parcel, red rim from behind on the hook's curve, black background, contrast about 10:1.
- **Camera movement:** static, 85mm.
- **Psychological hook:** a parcel on a hook is an odd, instantly readable image - "who is fishing with my delivery?" makes the viewer click.

```
Photoreal studio photo, wide 16:9, a small cardboard parcel hanging from a thin fishing line on a shiny steel hook, placed right of centre, hard cold cyan key light from upper left, red rim light tracing the hook's curve, smooth deep navy background, the left half completely empty, far right fading to black, 85mm lens, f/2.0. Avoid: readable text, labels, logos, people, hands, watermark.
```

**Negative prompt:**
```
readable text, letters, numbers, shipping labels with text, logos, brand marks, barcodes, people, hands, faces, fish, water, watermark, objects in the left half, cluttered background, cartoon, 3D render
```

## Variant C - recognition: the phone on the doormat

- **Composition:** 16:9, top-down view of a phone lying on a plain doormat, phone at about 62% width, screen showing a glowing banner with a small parcel pictogram; left 55% only dark doormat texture falling into shadow; far right black.
- **Camera / lens:** static, 35mm, f/2.8, top-down.
- **Lighting:** screen glow as key (cool blue) on the mat fibres; faint red ambient bounce from the right; rest in navy shadow.
- **Camera movement:** static, 35mm.
- **Psychological hook:** the doorstep where the parcel should be holds only the message - the viewer recognises the "where is it?" moment.

```
Photoreal top-down night photo, wide 16:9, a smartphone lying on a plain dark doormat right of centre, its screen showing a glowing banner with a small parcel pictogram and a soft unreadable blur for text, cool blue light on the mat fibres, faint red bounce from the right, left half dark empty mat falling into shadow, far right black, 35mm lens, f/2.8. Avoid: readable text, numbers, logos, people, watermark.
```

**Negative prompt:**
```
readable text, letters, numbers, prices, logos, doormat lettering, brand marks, app icons, people, hands, faces, watermark, objects in the left half, bright daylight, cartoon, 3D render
```

**Settings:** `python3 scripts/flux_image.py --prompt "<variant prompt>" --size 1344x768 --upscale 1920x1080 --seed 42 --out thumbnails/session-5-package-waiting-lie-bg.png`, then
`python3 scripts/thumbnail.py --image thumbnails/session-5-package-waiting-lie-bg.png --text "Your package *isn't* waiting" --tag "SESSION 5" --sub "diagnosis: fee-text fever" --layout right --out thumbnails/session-5-package-waiting-lie.png`

**Why:** Each scene is one object that says "scam parcel" without words, so the 4-word text does the rest.
Empty left 55% and a dark far right leave room for the text block and the Dr. Byte cutout.
Text matches the video's hook line, so title, thumbnail and video say the same thing (no misleading cover).
