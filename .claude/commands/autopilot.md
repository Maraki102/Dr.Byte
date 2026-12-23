---
description: Full free YouTube pipeline for one topic - trends, script with open loops and end-screen bridge, prompts, video and thumbnail, 3 Shorts with TikTok/Reels pack, private upload and log
argument-hint: "[topic]"
---

# /autopilot $ARGUMENTS

Run the whole pipeline for the topic **$ARGUMENTS** (if it is empty, ask Maria for the topic first),
following the "YouTube autopilot" rules in `CLAUDE.md` and Dr. Byte's voice (`.claude/youtube/voice.md`,
`shorts/DR-BYTE-BIBLE.md`, `shorts/FORMULA.md`, `brand-guidelines.md`) and the lessons in `memory/insights.md`. Answer Maria in Greek, short. Use only free tools;
if a step would cost credits or money, stop and ask. Never invent numbers, trends or results.

Set `SLUG` from the topic (`python3 -c "import sys;sys.path.insert(0,'scripts');from ytlib import slugify;print(slugify('$ARGUMENTS'))"`)
and start the log `logs/<date>-<SLUG>.md`: after every step append what was done, the files made and anything
that failed. Run `python3 -m unittest scripts/test_autopilot.py` once at the start; stop if it fails.

## Step A - Viral trends
1. `python3 scripts/trends.py "$ARGUMENTS" --subs <2-3 fitting subreddits>` → `trends/<date>-<SLUG>.json`.
2. YouTube: find outliers for the topic with the vidIQ tools (`vidiq_outliers`, read-only, no credits) or
   Composio YouTube search; note 5 videos that beat their channel and why (hook, title, length).
3. **Comment gaps:** `python3 scripts/comment_gaps.py fetch <id>` for the 2-3 strongest competitor videos on the
   topic, then `python3 scripts/comment_gaps.py analyze competitors/comments/<id>.json ...` → what viewers asked
   for and did not get. Build 2-4 candidate angles that answer a gap.
4. **Score gate (> 8/10 only):** put the candidates in a JSON list and run
   `python3 scripts/topic_score.py batch <ideas.json> --out trends/<date>-<SLUG>-scores`
   (Demand x2, Velocity x2, Competition, Feasibility, CPM; up to 3 honest search phrasings per angle).
   Only a `PASS` (total > 8.0) may go on. If the plan's topic of the day fails, try its other angles; if all
   fail, take the next unused plan row or the best passing gap idea, and log why. Never round up or edit a score.
   No passing idea at all → no video today: log it and tell Maria (scheduled run: summary only, nothing uploaded).
5. Pick the highest-scoring PASS in Dr. Byte's style and the series it belongs to
   (`brand-guidelines.md`: The Dr. Byte Files / Ask Dr. Byte / Session N); follow that series' structure and title pattern. A source that failed is reported as failed.

## Step B - Script and packaging
0. The script is written by the `scriptwriter` agent (Agent tool, subagent_type `scriptwriter`) with the idea,
   its score file and its gap; it refuses ideas at 8.0 or below. The rules below are what it follows.
1. Write the spoken script for the main video (60-180 s unless Maria asked otherwise): hook in the first
   5 seconds, something new every 3-4 seconds, and **Open Loops**: a small open question at least every
   30-45 s, each paid off later, the next opened before the last closes (rules in `CLAUDE.md`).
2. End with Dr. Byte's signature "That'll be fifty euros." and then the **End-Screen Bridge** (last 5-20 s):
   read `videos/CATALOG.md` (refresh it as its header says if it looks stale), pick the one Dr. Byte video that best continues this topic and write the line that makes the viewer
   need it. No goodbye, no "subscribe". Save the words only in `videos/<SLUG>/script.txt` and the full shot
   plan in `videos/<SLUG>/plan.md`, with every `[LOOP n opens/closes @ m:ss]` and `[BRIDGE -> <video id>]` marked.
   Check before moving on: no gap between loops longer than 45 s, every loop closed.
3. Mark 3 self-contained moments (15-50 s each) for the Shorts; each needs its own first-second hook and
   one loop that closes at its end.
4. **A/B titles:** exactly 3 high-CTR title variants for YouTube "Test & Compare" (each <= 60 characters,
   search phrase early, a different hook angle each: curiosity gap / direct verdict / "you" problem; all three
   true to the video, no fake numbers) - best first; then description (keyword in the first two lines, chapters if long), 10-15 tags,
   pinned comment, using the `youtube` / `yt-package` / `yt-seo` skills → `videos/<SLUG>/package.md`.
5. Show Maria the hook, the title and the script in the chat and continue unless she objects
   (the private upload in Step E is her final check).

## Step C - Video and thumbnail
1. Voice: `python3 scripts/voiceover.py videos/<SLUG>/script.txt videos/<SLUG>/` (defaults = Dr. Byte's voice, chosen by
   Maria 15.12.2026: en-US-BrianMultilingualNeural, rate +4%, pitch -6Hz; never change it without her OK).
   Write the script to be spoken like a person, not a robot: flowing sentences joined with commas and "and/so",
   "..." only for one deliberate beat (e.g. "Running diagnosis..."), no string of 3-word sentences each ending
   in a full stop (every full stop is a pause).
   → `voice.mp3`, `words.json`, `captions.srt`.
2. Prompts first: give every planned scene, still and clip to the `prompt-architect` agent
   (Agent tool, subagent_type `prompt-architect`, with the slug, the beat, the target tool and the seconds).
   It saves cinematic prompts in `prompt-vault/<SLUG>/`; build from those, not from the rough idea.
   Every generative prompt (hook still, Wan/LTX clips, thumbnail scenes) comes in the `/viral-prompt` format:
   3 variants A/B/C with Composition, Camera / lens, Lighting, Camera movement, Psychological hook and a
   Negative prompt. Generate the `pick:` variant first (Wan/LTX: `scripts/ltx_clip.py --negative "<its negative prompt>"`; FLUX: the avoid line stays in the prompt);
   if the result fails the look check, try the next variant before falling back to code animation.
3. Picture, built to the voice's length, with free tools only:
   - OpenMontage (`~/OpenMontage`, read its `AGENT_GUIDE.md`; pipelines `animated-explainer`, `animation`,
     `documentary-montage`), or the `cinecode` / `hyperframes` skills for code-made animation.
   - Dr. Byte's look: `shorts/ref/dr-byte-reference.jpg`. Never use other creators' footage.
   - Render 16:9 1920x1080 to `videos/<SLUG>/final.mp4` with the voice and captions burned in.
   - **Hook shot (0 - ~3 s, AI, free):** the prompt architect writes one striking realistic still prompt and one
     motion prompt for the hook. Still: `python3 scripts/flux_image.py --prompt "<still prompt>" --size 768x1344 --upscale 1080x1920 --out videos/<SLUG>/hook.png`;
     motion: `python3 scripts/ltx_clip.py --image videos/<SLUG>/hook.png --prompt "<motion prompt>" --seconds 3 --fit 1080x1920 --out videos/<SLUG>/clips/hook.mp4`
     (Wan 2.2 first, then LTX). FLUX never draws Dr. Byte himself (character lock: he comes from the reference
     image / code animation). Exit 3 on either = free quota used up: hook stays code-animated.
   - **Real B-roll for the rest (Pixabay 4K + Wikimedia Commons, free):** after the voice exists,
     `python3 scripts/broll.py plan videos/<SLUG>/words.json --after <hook end s> --out videos/<SLUG>/broll.json`
     cuts the narration into shots (one per sentence, 1.6-4 s, no gaps). The prompt architect then rewrites
     every shot's `query` (2-3 concrete visual English words that are likely tags, e.g. "credit card laptop",
     "empty gym", "phone notification"), sets `"sources": ["wikimedia"]` for historical facts (Files series),
     and `"source": "code"` for the shots where Dr. Byte himself must be on screen (scan, verdict, "fifty euros").
     Then `python3 scripts/broll.py build videos/<SLUG>/broll.json --out videos/<SLUG>/broll.mp4`
     downloads the best clip per shot (4K first; tags must match the query, else that shot stays code),
     cuts it to the shot's exact seconds at 1080x1920 30 fps in `videos/<SLUG>/broll-parts/shot-NN.mp4`.
     In the edit, each part sits under the narration at its shot's start time, so picture changes with every
     sentence; captions, cards and Dr. Byte stay on top. Look at one frame per shot (contact sheet) and swap any
     shot that does not show what is being said (new query, build again). Rules: real people in stock clips are
     never labelled as the scammer, victim or "patient" (prefer hands, screens, objects, places); copy the
     printed `CREDIT:` lines into the description (Wikimedia CC BY / BY-SA credit is mandatory).
     The Pixabay key is read from `PIXABAY_API_KEY` (environment variable or the gitignored `.env`); without it
     only Wikimedia is searched.
   - **Dr. Byte talks (alive + lip sync, free):** every shot where Dr. Byte is on screen (scan, verdict,
     prescription, "fifty euros") uses `shorts/ref/dr-byte-idle.mp4` (he breathes, blinks, his eye glows), lip-synced
     to his words: `python3 scripts/lipsync.py --audio videos/<SLUG>/voice.mp3 --start <s> --end <e> --out videos/<SLUG>/clips/drbyte-<n>.mp4`.
     LatentSync costs ~180 s of the free daily GPU quota per call, so: join his lines into as few calls as possible,
     and spend the quota on lip sync FIRST, the AI hook second. Exit 3 (quota used up) = run the same command with
     `--no-sync` (he still moves, the line plays as his voice-over) and note it in the log.
   - Living shots (LTX, free): for the scenes the prompt architect marks `clip: ltx`, turn the still (the
     reference image or a frame of the code animation) into a 5 s moving clip before the edit:
     `python3 scripts/ltx_clip.py --image <still> --prompt "<LTX prompt from prompt-vault>" --seconds 5 --fit 1080x1920 --out videos/<SLUG>/clips/<scene>.mp4`
     and use the clip as that scene's background layer (cards, text and captions stay on top). Exit code 3 =
     free GPU quota used up: keep the code-animated version of that scene and note it in the log; never switch
     to a paid video tool without Maria's yes.
4. Audio pass (mandatory, copyright-safe): music only from Pixabay -
   `MUSIC=$(python3 scripts/pixabay_audio.py pick --kind music --mood "<mood of the video>")` (her Pixabay library
   `audio/library/`, each track with its pixabay.com credit; copy the printed `CREDIT:` line into the description).
   Exit 3 = no Pixabay track: leave `--music` out and the original generated bed is used. SFX are generated by
   `audio_mix.py` itself. Never music from any other source.
   `python3 scripts/audio_mix.py videos/<SLUG>/final.mp4 --out videos/<SLUG>/final-mix.mp4 --auto-cuts --pops <text pop-in times> [--music "$MUSIC"]`. Listen-check: words clear over the
   bed, whooshes land on cuts. From here on use `final-mix.mp4` as the main video.
5. Look at stills from the render (start, middle, end) before calling it done.
   **Mobile check (before any approval or upload):** `python3 scripts/phone_check.py videos/<SLUG>/final-mix.mp4 --words videos/<SLUG>/words.json`
   (and on every Short) takes 3 frames with captions and shows them at real iPhone size in `phone-check/phone-check.png`.
   Open the sheet (Read) and confirm every caption word is readable at 1x and no text sits in a red zone;
   `RESULT FAIL` (captions under 14 pt on the phone) = make captions bigger and render again. Log the result.
6. **A/B thumbnails:** exactly 3 high-CTR variants for YouTube "Test & Compare" (their text and any scene prompt
   also come from `prompt-architect`), designed HTML/CSS rendered locally to 1920x1080 (free, no AI service):
   `python3 scripts/thumbnail.py --text "Your *laptop* is lying" --sub "<optional line>" --out thumbnails/<SLUG>-a.jpg`,
   `thumbnails/<SLUG>-b.jpg` with `--layout left` and another text angle, `thumbnails/<SLUG>-c.jpg` with another
   `--tag`/word and/or `--image <scene>`. Each shows something that is really in the video. List the 3 titles and
   3 thumbnails in `package.md` under "A/B test" (Maria starts Test & Compare in YouTube Studio; the upload uses A).
   *Stars* mark the yellow word; 2-5 words; Dr. Byte comes from `shorts/ref/dr-byte-reference.jpg`;
   `--image <scene>` adds a background picture. Look at both and check they read at phone size.

## Step C2 - Shorts with the Remotion template (preferred for Shorts)
Follow the "Rules for Shorts" in `CLAUDE.md` (18-25 s, instant hook, seamless loop, no generic prompts).
1. `python3 scripts/voiceover.py videos/<SLUG>/script.txt videos/<SLUG>/` (Brian +15%, pauses cut).
2. Write `videos/<SLUG>/broll.json` (shots about 2 s long, aligned to phrases; per shot `query` + `"sources":["pixabay"]`, or
   `card` / `image` for designed shots; optional `label`, `shake`), then `python3 scripts/broll.py build videos/<SLUG>/broll.json --out videos/<SLUG>/broll.mp4`.
   Look at one frame per shot: swap any clip that shows a readable face under the captions or does not match the line.
3. `python3 scripts/remotion_short.py videos/<SLUG> --keywords a,b,c` -> `final.mp4`, then
   `python3 scripts/audio_mix.py videos/<SLUG>/final.mp4 --out videos/<SLUG>/final-mix.mp4` (bed + ducking + -14 LUFS; SFX are already in).

## Step D - Three vertical Shorts
`python3 scripts/make_shorts.py videos/<SLUG>/final-mix.mp4 --words videos/<SLUG>/words.json --segments <a-b> <c-d> <e-f> --out shorts/<SLUG>/`
Check one frame of each Short: captions readable, nothing important in the bottom 20% or right 15%.
Social pack for YouTube Shorts, TikTok and Instagram Reels:
1. `python3 scripts/social_pack.py build shorts/<SLUG>/ --words videos/<SLUG>/words.json --segments <a-b> <c-d> <e-f>`
2. Fill every field of `shorts/<SLUG>/social.json` in Dr. Byte's voice (English): on-screen hook (max 8 words,
   matching `spoken_first_2s`), cover text (2-5 words), loop line, YouTube title + description with #shorts,
   TikTok caption, Reels caption, 3-5 hashtags, first comment. No fake numbers or fake urgency.
3. `python3 scripts/social_pack.py check shorts/<SLUG>/` must pass; it writes the copy-paste sheet
   `shorts/<SLUG>/social.md`. Nothing is posted to TikTok or Instagram by this command.

## Step E - Upload (Private, or scheduled 18:00 for the daily Short) and log
1. Send Maria the finished files with SendUserFile (main video, thumbnails, Shorts, `shorts/<SLUG>/social.md`).
2. Upload the main video and each Short as **private** (or scheduled with `publishAt`, still private until then):
   **unattended default:** `python scripts/composio_upload.py --file <mp4> --title ... --description-file ... --tags ...`
   (Composio MCP with `COMPOSIO_USER_API_KEY`, no login; private by default; prints `VIDEO_ID`; exit 5 = wrong channel).
   For the scheduled daily Short / Saturday episode with all gates passed add `--publish-at 18:00` / `--publish-at 19:00`:
   YouTube itself makes it public then (`PUBLISH_AT` line; exit 6 = uploaded but not scheduled, stays private).
   Otherwise `youtube-uploader-mcp` (`upload_video`, then `update_video` for the thumbnail) if it is connected,
   or Composio `YOUTUBE_MULTIPART_UPLOAD_VIDEO` with `privacyStatus: "private"` and `YOUTUBE_UPDATE_THUMBNAIL`.
   Alternative (Google API directly; needs `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`): `python3 scripts/yt_upload.py check`, then
   `python3 scripts/yt_upload.py upload <file.mp4> --title "..." --description-file <d.txt> --tags a,b [--daily-18 | --publish-at <ISO UTC>] [--ai-disclosure]` (always private).
   Never set a video public in this command: going public needs Maria's explicit OK #2.
   **Exception - the daily scheduled Short (standing OK in CLAUDE.md):** it is uploaded with a scheduled publish
   time of 18:00 Europe/Zurich the same day (`publishAt`; if 18:00 has passed, the next day 18:00), so it goes
   public by itself - ONLY when every gate below passes. If any gate fails, it stays private, and Maria gets the
   reason and decides.
   Gates (all must pass, write each result in the log):
   a. Facts: every claim has a source in `plan.md`; no invented numbers; no real private person; no medical or
      financial promise (practical tips only).
   b. Originality: our own script, voice and Dr. Byte on screen; stock/AI shots cover at most ~70% of the runtime.
   c. Rights: music is our generated bed or a Pixabay track with its credit in the description; stock only Pixabay/Wikimedia (free licences),
      credits in the description; no other creators' footage, logos or game footage.
   d. Packaging: title <= 60 characters and matches the video; thumbnail shows something that is in the video;
      3-5 hashtags; description first 2 lines carry the search phrase; if realistic AI shots are used, the
      "altered or synthetic content" setting (when the tool supports it) or the line "Some scenes are AI-generated."
   e. Technical: 1080x1920, under 60 s, hook in the first second, captions in sync, no text over faces,
      `scripts/phone_check.py` RESULT PASS and the sheet checked by eye,
      loudness about -14 LUFS, `python -m unittest scripts/test_autopilot.py` passes.
   f. Safety: nothing shocking, violent or sexual; scam topics show objects/screens, never a real person as
      the scammer or victim; at most one public Short from automation per day (check CATALOG for today).
3. Add the new video(s) to the top of `videos/CATALOG.md` (status private), and in the log remind Maria
   to set the end screen to the bridged video when she makes it public.
4. Finish `logs/<date>-<SLUG>.md`: video ids and links, files, sources used, what failed, time taken.
5. Commit the scripts, packages, prompts, catalog and log (not the large media), push to the working branch, and tell Maria in
   Greek: what was made, the private links, and what she needs to approve to make it public.
