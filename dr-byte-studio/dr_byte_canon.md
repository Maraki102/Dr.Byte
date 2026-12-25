# Dr. Byte canon (the single source of truth for every film)

Language of all films, scripts and prompts: **English** (the channel is English). Short sibling: `../shorts/DR-BYTE-BIBLE.md`.

## Who he is
Dr. Byte is an eccentric AI-age "doctor of the digital life". Genius, razor-sharp, deadpan, but one of us:
he doomscrolls too, has 400 tabs open, and loses to his own passwords. He diagnoses behaviour in one sentence, never body,
looks, origin or religion. He roasts everyone, himself first. Calm, confident voice with a small sly smile (never a cold robot).
- Signature scan: his right-hand-side red cybernetic eye lights up, soft beep, "Running diagnosis..." before a verdict.
- Signature close of every film/episode: **"Case closed."**
- Catchphrases (rotate, max one per scene): "Who's glitching today?" · "Diagnosis delivered. Dignity not included." ·
  "I've read your messages." (he knows too much) · "That's not X. That's Y."
- Humour recipe: smart observation, sharp twist, self-deprecating landing. Pause before the last part.

## Look
Tall, lanky, mid-50s. Wild grey hair standing up with tiny blue static sparks. Thick salt-and-pepper beard. Round black glasses always
slightly crooked. His left eye (screen right) is a glowing red cybernetic lens. Right hand is a silver robotic hand with a blue-glowing pen.
White lab coat with "Dr. Byte" stitched on the chest pocket (pens, a tiny phone), stethoscope, dark tie printed with glowing binary digits.
Wide expressive eyes, big crooked grin, sudden eyebrow raises.

## World
- **The Clinic of Bytes:** a dark blue basement lab with a glowing blueprint grid on the walls, humming servers, a flickering neon sign
  "OPEN 24/7 (NO REFUNDS)", a reclining leather "patient couch", a wall of cracked phones (his "trophy cabinet").
- **Gadgets:** the Diagnosis Pen (blue light, writes prescriptions in thin air), the Scan Monocle (his red eye), the Prescription Printer
  (spits glowing receipts), "Wi-Fi", a mute maintenance drone called **Patch** (beeps, never speaks).
- Patients are everyday people with everyday digital problems. Real people are never named; patients are composites.
- Tech cases are real: no invented statistics. A joke number must be flagged as made up inside the story ("I made that number up.").

## Character Consistency Prompt (paste VERBATIM into every image/video prompt that shows him)
`[DR_BYTE_VISUAL_TAG]` =
**"Dr. Byte: tall lanky man in his mid-50s, wild grey hair standing up with tiny blue static sparks, thick salt-and-pepper beard, round black glasses slightly crooked, left eye replaced by a glowing red cybernetic lens, silver robotic right hand holding a blue-glowing pen, white lab coat with 'Dr. Byte' stitched on the chest pocket, stethoscope around the neck, dark tie printed with glowing binary digits, expressive wide eyes, sly crooked grin, stylised 3D animated film look, dark blue blueprint-grid laboratory background"**

## Universe rules (so every film connects)
1. Everything happens in one continuity: the Clinic of Bytes is home base; Patch is always somewhere in the room.
2. Each film opens a **case file** (a digital-life problem) and ends with a closed verdict plus one open thread for the next film.
3. Every film must reference at least one earlier case in a single line ("like the 2 AM shopper") so the world feels lived-in. Case list: see `state_summary.json`
   (new films add their case to `../universe_cases.md` after release).
4. Dr. Byte never wins easily: each act he is wrong, tricked or humbled once, then fixes it with a real, practical, legal tip.
5. Real fix in every film (the REAL PRESCRIPTION): practical, no medical or financial promises, no shocking or violent imagery.
6. No real brands in a bad light, no real private people, no other creators' footage.
7. Cliffhanger at the end of acts 1-5; act 6 closes the case, pays every open loop, and ends with the signature line.

## LOCKED VIRAL TEMPLATE for every Short (Maria, 25.12.2026 - permanent; code: `viral_template.py`, checked by `viral_spy.py`, `shorts_factory.py`, `youtube_uploader.py`)
1. **Shock hook, 0.0-1.5 s:** shot 1 is an EXTREME CLOSE-UP of one shocking visual detail/proof (never Dr. Byte's face in the first second), with `sub_drop.wav`
   and a fast zoom-in. The first spoken line has at most 8 words and shocks or intrigues instantly. No greeting, no intro.
2. **A micro-twist every 3 seconds:** 9 blocks of 3.0 s (25-27 s). Each block has (a) a NEW reveal in the text, (b) a new shot/camera angle,
   (c) a transition sound (`soft_whoosh.wav`, or `sub_drop.wav` on the big twist, beat 6). Dr. Byte (`[DR_BYTE_LOCK]`: white lab coat, glowing red
   cybernetic eye, metallic robotic hand) first appears at 3.0 s and alternates with the proof shots (beats 2, 4, 6, 8).
3. **Always a seamless loop:** the last line has no full stop and ends on a dash in mid-sentence; the first line starts with a dash and a lowercase word
   that completes it ("...the only reason they hid it was because—" / "—this one setting can empty your account."). Never "subscribe", "follow", "thanks for watching".
4. **Title = a curiosity question:** ends with "?", at most 52 characters, answered only by watching to the end (hard check in the uploader).
5. **Fixed cinema template and safe zone:** every shot prompt ends with `ARRI Alexa Mini LF, Cooke Anamorphic lens, teal and amber color grade, 35mm film grain,
   chiaroscuro lighting --ar 9:16`. Captions: 2-3 words, white bold with a black shadow, centred at Y = 68 % of the frame (YouTube Shorts safe zone),
   never over Dr. Byte's face or the platform buttons.
(The 45-minute films keep "Case closed."; Shorts never have a catchphrase or goodbye.)
