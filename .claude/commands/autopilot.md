---
description: Full free YouTube pipeline for one topic - trends, script and SEO, video and thumbnail, 3 Shorts, private upload and log
argument-hint: "[topic]"
---

# /autopilot $ARGUMENTS

Run the whole pipeline for the topic **$ARGUMENTS** (if it is empty, ask Maria for the topic first),
following the "YouTube autopilot" rules in `CLAUDE.md` and Dr. Byte's voice (`.claude/youtube/voice.md`,
`shorts/DR-BYTE-BIBLE.md`, `shorts/FORMULA.md`). Answer Maria in Greek, short. Use only free tools;
if a step would cost credits or money, stop and ask. Never invent numbers, trends or results.

Set `SLUG` from the topic (`python3 -c "import sys;sys.path.insert(0,'scripts');from ytlib import slugify;print(slugify('$ARGUMENTS'))"`)
and start the log `logs/<date>-<SLUG>.md`: after every step append what was done, the files made and anything
that failed. Run `python3 -m unittest scripts/test_autopilot.py` once at the start; stop if it fails.

## Step A - Viral trends
1. `python3 scripts/trends.py "$ARGUMENTS" --subs <2-3 fitting subreddits>` → `trends/<date>-<SLUG>.json`.
2. YouTube: find outliers for the topic with the vidIQ tools (`vidiq_outliers`, read-only, no credits) or
   Composio YouTube search; note 5 videos that beat their channel and why (hook, title, length).
3. Pick ONE angle in Dr. Byte's style that the evidence supports. A source that failed is reported as failed.

## Step B - Script and packaging
1. Write the spoken script for the main video (60-180 s unless Maria asked otherwise): hook in the first
   5 seconds, something new every 3-4 seconds, Dr. Byte's signature close. Save the words only in
   `videos/<SLUG>/script.txt` and the full shot plan in `videos/<SLUG>/plan.md`.
2. Mark 3 self-contained moments (15-50 s each, each with its own hook) for the Shorts.
3. Title (3 options, best first), description (keyword in the first two lines, chapters if long), 10-15 tags,
   pinned comment, using the `youtube` / `yt-package` / `yt-seo` skills → `videos/<SLUG>/package.md`.
4. Show Maria the hook, the title and the script in the chat and continue unless she objects
   (the private upload in Step E is her final check).

## Step C - Video and thumbnail
1. Voice: `python3 scripts/voiceover.py videos/<SLUG>/script.txt videos/<SLUG>/ --voice en-US-GuyNeural --rate=-5%`
   → `voice.mp3`, `words.json`, `captions.srt`.
2. Picture, built to the voice's length, with free tools only:
   - OpenMontage (`~/OpenMontage`, read its `AGENT_GUIDE.md`; pipelines `animated-explainer`, `animation`,
     `documentary-montage`), or the `cinecode` / `hyperframes` skills for code-made animation.
   - Dr. Byte's look: `shorts/ref/dr-byte-reference.jpg`. Never use other creators' footage.
   - Render 16:9 1920x1080 to `videos/<SLUG>/final.mp4` with the voice and captions burned in.
3. Look at stills from the render (start, middle, end) before calling it done.
4. Thumbnail: designed HTML/CSS rendered locally to 1920x1080 (free, no AI service):
   `python3 scripts/thumbnail.py --text "Your *laptop* is lying" --sub "<optional line>" --out thumbnails/<SLUG>-a.jpg`
   and a second variant with `--layout left` (and/or another `--tag`/text) as `thumbnails/<SLUG>-b.jpg`.
   *Stars* mark the yellow word; 2-5 words; Dr. Byte comes from `shorts/ref/dr-byte-reference.jpg`;
   `--image <scene>` adds a background picture. Look at both and check they read at phone size.

## Step D - Three vertical Shorts
`python3 scripts/make_shorts.py videos/<SLUG>/final.mp4 --words videos/<SLUG>/words.json --segments <a-b> <c-d> <e-f> --out shorts/<SLUG>/`
Check one frame of each Short: captions readable, nothing important in the bottom 20% or right 15%.
Write a title, description and #shorts tags for each Short into `shorts/<SLUG>/package.md`.

## Step E - Upload (Private) and log
1. Send Maria the finished files with SendUserFile (main video, thumbnail, Shorts).
2. Upload the main video and each Short as **private** (or scheduled with `publishAt`, still private until then):
   `youtube-uploader-mcp` (`upload_video`, then `update_video` for the thumbnail) if it is connected,
   otherwise Composio `YOUTUBE_MULTIPART_UPLOAD_VIDEO` with `privacyStatus: "private"` and `YOUTUBE_UPDATE_THUMBNAIL`.
   Never set a video public in this command: going public needs Maria's explicit OK #2.
3. Finish `logs/<date>-<SLUG>.md`: video ids and links, files, sources used, what failed, time taken.
4. Commit the scripts, packages and log (not the large media), push to the working branch, and tell Maria in
   Greek: what was made, the private links, and what she needs to approve to make it public.
