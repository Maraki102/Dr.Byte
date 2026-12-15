# Dr. Byte - brand guidelines

Who he is: `shorts/DR-BYTE-BIBLE.md`. Voice: `.claude/youtube/voice.md`. Format rules: `shorts/FORMULA.md`.
Look and prompts: `prompt-vault/README.md`. What the data says works: `memory/insights.md`.

## Brand in one line
A deadpan AI doctor who diagnoses the small digital and everyday habits we all have - sharp, specific,
and always on the viewer's side (he has the same bad habits).

## Fixed elements (every video, every series)
- **Scan:** the red eye lights up, a short "beep", "Running diagnosis..." before every verdict.
- **Signature close:** "That'll be fifty euros." - then the End-Screen Bridge (no goodbye).
- **Look:** navy clinic, cyan rim light, red eye glow, yellow only for on-screen key words.
- **Sound:** original ambient bed ducked under the voice, whoosh on cuts, soft pop on text (`scripts/audio_mix.py`).
- **Never:** body or origin jokes, real people mocked by name, fake numbers presented as real,
  other creators' footage, game footage or logos, "hey guys", "don't forget to subscribe".

## The 3 recurring series
Each series has the same opening, the same structure and its own number, so viewers learn what to expect
and come back for the next episode. Title format and the series tag are fixed; the topic changes.

### 1. 📁 The Dr. Byte Files - true strange cases (the reach engine)
- **What:** a real, verifiable odd story (a con man, a strange invention, a bizarre record), told as a
  medical case file, ending with what it says about us today.
- **Length:** Shorts 35-55 s; every 2 weeks a long compilation (8-12 min) of 10 files.
- **Structure:** cold open on the strangest moment → "Case file #N" stamp → 3 beats of the story with
  one open loop → the twist → Dr. Byte's diagnosis of the modern version → "That'll be fifty euros." → bridge
  to the next file.
- **Title pattern:** `He/She/They + unbelievable action... + consequence` (e.g. a con man sells a landmark twice).
- **Rule:** facts must be checkable; sources noted in `videos/<slug>/plan.md`. No invented history.
- **Earns:** shares and saves ("I didn't know that").

### 2. 🩺 Ask Dr. Byte - answers to real comments (the community engine)
- **What:** one real viewer comment or question (with permission or anonymised, never a fake one),
  one scan, one verdict line. Pinned reply links to the episode.
- **Length:** 8-20 s, one shot, cheap and frequent (2-3 a week).
- **Structure:** the comment appears on screen (0-1 s) → scan beep → one-line diagnosis (observation,
  twist, self-own) → loop line back to the comment.
- **Title pattern:** `"<the question in their words>" - Dr. Byte answers`.
- **Earns:** comments (people write to get picked) and loyalty.

### 3. 🛋️ Session N - the weekly patient (the loyalty engine)
- **What:** a numbered therapy session with one everyday "patient" habit (doomscrolling, 47 tabs,
  seven alarms, voice messages, 2 AM shopping carts). Continues the existing "Dr. Byte's Session 1-3".
- **Length:** Shorts 30-50 s, one fixed day per week; a long "Sessions" compilation every month.
- **Structure:** patient on the couch says one line → "Session N" title card → three symptoms, each
  sharper → scan → diagnosis + prescription (a joke one, clearly a joke) → "That'll be fifty euros." →
  bridge: "Next session: <next patient>".
- **Title pattern:** `Dr. Byte's Session N: The <habit> <Lie/Truth/Cure>!`
- **Earns:** subscriptions (people follow to see the next session).

## Rhythm
- Weekly: 3x Files, 2-3x Ask Dr. Byte, 1x Session (fixed day). Adjust only from `/review` results.
- Every video names its series in `videos/<slug>/plan.md` (`Series: Files | Ask | Session`) so `/review`
  can compare series.
- The Lucia couple sitcom from the 90-day plan stays a side format with original characters only,
  never game footage, logos or the game's own characters' looks.
