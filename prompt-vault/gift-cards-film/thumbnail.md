# Thumbnail - Why Scammers Only Ask for Gift Cards (45-min dark documentary)

**Idea:** Dr. Byte, calm in a clinic, points his pen at the one object the scammer always wants: a scratched gift card. The viewer reads "they want the cards" and wants the diagnosis.

**Target tool:** `scripts/thumbnail.py` (HTML/CSS layout, 1920x1080). Not rendered yet.

## Text and layout (approved brief)

- **Text (4 words, yellow word):** `Scammers Want *Gift Cards*`
- **Tag (red label, top of text block):** `CASE FILE`
- **Sub (cyan line, under text):** `Hang up. Call the number on your own card.`
- **Layout:** `right` (Dr. Byte on the right, text on the left). Text block sits in the left 55%, x about 90-1000 px, vertically centred.

## Scene frame (real darkened stock picture behind)

Concrete object: one plain gift card, face up, with a silver scratch panel half scratched away, lying on a dark desk. Only one card is the subject. No logos, no colours that read as a retailer, no readable numbers.

Light: one cool cyan key from top-left, the red monocle eye of Dr. Byte as the warm motivated light on the right. Darken the stock picture to about 40% brightness and lay the navy `#071a45` over it at 60% so the card reads but the room falls into dark. Contrast high, shallow depth of field, the card sharp, the background soft.

Stock query (Pixabay / Wikimedia, pick a frame that matches): `scratched gift card hand dark desk`. Hands only, no face, no screen with readable content.

## Final prompt (paste into the layout brief)

> A dark, high-contrast 16:9 documentary still. Left 55 percent is clear dark navy space for the text. In the lower right, one plain gift card lies face up on a dark desk, its silver scratch panel half scratched away, sharp and central, the only object in focus. A hand (no face in frame) rests beside it. One cool cyan key light falls from the top left, and the room drops into near-black. Dr. Byte stands to the right of the card, half-turned, with the chrome robotic right hand holding a glowing blue pen that points at the scratched card, like a doctor pointing at an X-ray. The red eye glows as the motivated light on his face. Clean 3D render feel with soft volumetric haze and a faint blueprint grid in the background. Mood: deadpan clinic, calm and amused.
>
> Dr. Byte, a stylised 3D animated cartoon scientist-doctor in a high-end animated-feature look: wild electrified grey-white hair with small blue sparks, thick grey beard, black rectangular glasses sitting crooked, a glowing red cybernetic monocle-eye over his left eye (viewer's right), one human eye wide and amused, a sly half-smile, white lab coat with a stethoscope, dark tie with a pattern of 0s and 1s, "Dr. Byte" written on the coat pocket, a chrome robotic right hand holding a glowing blue pen. Same face and proportions as the reference image.

**Reference:** `shorts/ref/dr-byte-reference.jpg` (passed to `--character`, default in the script).

## Settings

- Aspect: 16:9, 1920x1080 (`--scale 1.5`)
- Command (not run): `python3 scripts/thumbnail.py --text "Scammers Want *Gift Cards*" --tag "CASE FILE" --sub "Hang up. Call the number on your own card." --layout right --image <darkened stock frame> --out thumbnails/gift-cards-film-a.png`
- Yellow `#FFE600` on the starred words only; cyan `#4fd8ff` sub line; red `#ff2d3a` tag.
- Seed: none (HTML layout).

## Negative / avoid

- Any readable face (no human face anywhere; Dr. Byte comes only from the reference picture).
- Readable card numbers, PINs, barcodes, codes, or any retailer / bank / real brand logo or brand colours on the card.
- Money amounts, percentages, or any number that could read as a real statistic.
- Extra text beyond the four words, the tag and the sub line; no captions baked into the picture.
- Extra fingers, warped glasses, duplicated monocle, a second Dr. Byte.
- Any real person as scammer or victim; no phone screen showing a real chat.
- "In the style of" any creator or studio; other channels' looks.
- Cluttered desk; more than one object in focus.

## Why

1. The text is the film title's promise in four words, so the title and thumbnail match (no misleading metadata).
2. One card and one pen point at the same spot, so the eye lands on the object the scam is built on.
3. The sub line states the real fix from the case file, which is the reason to click.
