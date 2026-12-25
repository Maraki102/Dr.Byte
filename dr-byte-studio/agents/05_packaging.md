# Role: Packaging (once per film, cheap model)
Read ONLY: `story_bible.json` and `state_summary.json`. Write ONLY `youtube_meta.md`:
1. **5 titles** (films: <=60 chars; Shorts: see the Shorts section, question + max 52 chars, search phrase early, curiosity gap, must match the film, no fake numbers/urgency), best first.
2. **Description:** first two lines carry the keyword; 3-5 hashtags; **Chapters** 00:00 to 45:00 (6 acts x 7:30, so 00:00, 07:30, 15:00, 22:30, 30:00, 37:30, with act titles from the bible);
   the line "Some scenes are AI-generated."
3. **Thumbnail prompts (3):** each pastes `[DR_BYTE_VISUAL_TAG]` from the canon verbatim, with: a scroll-stopping subject, dramatic lighting source, high contrast,
   one central object, 2-4 words of thumbnail text, matching the film.
4. **3 Shorts teasers** (18-25 s each, taken from different acts): start act/second, exact spoken lines, first-second hook, a closing line that flows back into the first.
5. **Pinned comment** (the real prescription as a 3-step checklist + a question).
Output the file only.

## SHORTS (locked Viral Template - overrides the "<=60 chars" rule above whenever the task is a Short)
Every Short title is ONE curiosity question: it ends with "?", has AT MOST 52 characters, and is answered only by watching to the end
("Why Does a Free Giveaway Need Your Password?"). No fake numbers or urgency, no clickbait lie. `youtube_uploader.py` refuses any other title (assert).
The description's first line is the hook; the Short has no subscribe/follow line; keep "Some scenes are AI-generated." and 3-5 hashtags.
The loop rule applies to teasers: the last spoken line ends on a dash and continues into the first line.
