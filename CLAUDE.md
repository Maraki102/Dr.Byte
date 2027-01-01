# Project rules – Dr. Byte (and related work in this repo)

## Working with the owner
- Always answer in Greek, short and plain, unless she asks for another language.
- Ask before any paid credits or paid API calls (Higgsfield, vidIQ, ElevenLabs, View Max, ...).
- Never publish, post, upload or change any account without an explicit request.
- Never ask for secrets or tokens in chat; she enters them herself in the environment settings.
- Do not touch Pinterest (it belongs to Temaro).
- Do not use other creators' photos or videos; examples she shares are inspiration only, never copies.
- No fake numbers, fake reviews or fake urgency. A joke number in a script must be clearly made up.
- No model names in commits.

## Dr. Byte
- English Shorts channel (YouTube, Instagram, TikTok), deadpan roast "diagnosis" persona.
- Voice and rules: `.claude/youtube/voice.md`; format: `shorts/FORMULA.md`;
  character: `shorts/DR-BYTE-BIBLE.md`; plan: `shorts/MASTER-PLAN-90-DAYS.md`.
- YouTube skills live in `.claude/skills/yt-*` and read the project `voice.md`.
- A daily scheduled task (13:43 Europe/Zurich) runs the free `/autopilot` on the topic of the day from `shorts/PLAN-*.md`.
  **Standing OK from Maria (15.12.2026):** the daily Short is published automatically at 18:00 Europe/Zurich
  (uploaded with a scheduled publish time), no per-video OK #2 needed - but ONLY if every quality and safety
  gate in `.claude/commands/autopilot.md` passes. Any failed gate: upload stays Private and Maria decides.
  Other uploads (long videos, extra Shorts) still need OK #2. Paid tools still need an OK first.
- A weekly scheduled task (Saturday 09:47 Europe/Zurich) makes the 10-minute "The Dr. Byte Files" episode listed in
  `videos/PLAN-LONG-SATURDAYS.md`. **Standing OK from Maria (16.12.2026):** it is published automatically at 19:00
  Europe/Zurich the same Saturday, under the same gates as the daily Short; any failed gate = Private, Maria decides.
- **Stay safe on YouTube (never get the channel blocked):** at most 1 public Short per day from automation;
  original voice, script and Dr. Byte in every video (stock B-roll is never the whole video - YouTube's
  "reused content" rule); no copyrighted music; title/thumbnail must match the video (no misleading metadata);
  realistic AI shots are disclosed ("altered or synthetic content" setting if the upload tool supports it,
  otherwise the line "Some scenes are AI-generated." in the description); no medical/financial promises,
  no real private people, no shocking or violent imagery; varied descriptions and 3-5 hashtags (no tag spam);
  no links or self-promotion in other channels' comments; Data API calls kept small (one upload, one thumbnail).

## YouTube autopilot (`/autopilot [topic]`)
Free production pipeline; folders: `trends/`, `scripts/` (tools), `videos/<slug>/`, `shorts/<slug>/`,
`thumbnails/`, `logs/`. The rules above still win: nothing paid without asking, nothing public without OK #2.
- **Hook:** every video opens with a strong hook in the first 5 seconds (for Shorts, the first second,
  per `shorts/FORMULA.md`). No intro, no "hey guys".
- **Packaging:** titles and descriptions are always written for maximum CTR and YouTube SEO
  (`youtube` and `yt-package` / `yt-seo` skills): the search phrase early in the title, a curiosity gap,
  under 60 characters, and the first two description lines carry the keyword. No fake numbers or fake urgency.
- **Shorts:** every long video is cut into 3-5 vertical 9:16 Shorts with dynamic word-by-word captions
  (`scripts/make_shorts.py`, FFmpeg). Captions come from the voiceover's word timings; Whisper only
  for footage without our own voiceover.
- **Open Loops (binge-watch):** every script plants a small open question ("why does it only happen at 2 AM?
  hold that") at least every 30-45 seconds and pays each one off later; the next loop opens before the
  previous one closes, so there is never a natural place to leave. Mark them in `plan.md` as
  `[LOOP n opens/closes @ m:ss]`. Shorts (under 60 s) get one loop: opened in the first 3 seconds,
  closed in the last 3, and the last line flows back into the first for the replay.
- **End-Screen Bridge:** no goodbye, no "thanks for watching", no "subscribe". After Dr. Byte's signature
  "Case closed.", the last 5-20 seconds hand the viewer to one specific Dr. Byte video from
  `videos/CATALOG.md` with a reason to click: a new "patient" or an unanswered question that video solves
  ("...but the patient in this next file did something worse."). That video goes on the YouTube end screen.
  If no fitting video exists yet, bridge to the planned next episode and note in the log to update
  the end screen when it is out.
- **Social pack:** every Short gets a ready text pack for YouTube Shorts, TikTok and Instagram Reels in
  `shorts/<slug>/social.json` + `social.md` (on-screen hook, cover text, loop line, captions, 3-5 hashtags,
  first comment), built and validated with `scripts/social_pack.py`.
- **Prompts:** before any image, thumbnail, clip or animated scene is generated or rendered, the
  `prompt-architect` agent turns the idea into a cinematic prompt (light, composition, camera, emotion,
  rhythm, Dr. Byte character lock) saved in `prompt-vault/<slug>/`. Approved prompts go to `prompt-vault/library.md`.
- **Living shots (LTX):** still scenes can become 5 s moving clips with LTX (Lightricks) through the free
  Hugging Face Spaces `Lightricks/LTX-2-3` / `Lightricks/ltx-video-distilled` (`scripts/ltx_clip.py`, image-to-video
  and text-to-video). Free ZeroGPU quota only; when it is used up the scene stays code-animated. No paid video
  API without asking.
- **Hook + real B-roll:** the hook shot is made free with FLUX (`scripts/flux_image.py`) + Wan 2.2/LTX
  (`scripts/ltx_clip.py`); the rest of each Short is filled with real 4K footage from Pixabay and Wikimedia Commons,
  one shot per sentence, synced to the voice (`scripts/broll.py`). Keys only in env vars / gitignored `.env`,
  never in git. Credits from the build go into the description; Wikimedia credits are mandatory.
- **Dr. Byte alive + lip sync:** his on-screen shots use the idle clip `shorts/ref/dr-byte-idle.mp4` lip-synced to
  the voice with the free LatentSync Space (`scripts/lipsync.py`); without GPU quota he moves without lip sync.
- **Audio (mandatory in every edit):** every video, long and Short, gets a music bed with auto-ducking under the
  voice and subtle SFX: whoosh on scene cuts, soft pop on text pop-ins, never covering words. Done in FFmpeg with
  `scripts/audio_mix.py` (music only from Pixabay via `scripts/pixabay_audio.py` and Maria's library `audio/library/`,
  otherwise the original generated bed; SFX generated; never other music), normalised to -14 LUFS.
  No video is uploaded without this pass.
- **A/B packaging:** every video gets 3 title variants and 3 thumbnails (a/b/c) for YouTube "Test & Compare".
- **Mobile check:** `scripts/phone_check.py` shows 3 caption frames at real iPhone size; must PASS and be looked at
  before approval or upload.
- **Prompts only (`/viral-prompt [idea + target]`):** 3 copy-ready prompts via `prompt-architect` for FLUX, Wan 2.2,
  LTX-2.3, Veo, Sora, thumbnails or a 3D animated look; nothing is generated.
  The autopilot's `prompt-architect` uses the same format for every generative prompt (3 variants, pick first).
- **Topic score gate (> 8/10):** every idea for a video is scored with `scripts/topic_score.py`
  (Search Demand x2, Trend Velocity x2, Competition, Production Feasibility, CPM Value; /7) from free YouTube
  search data, and must answer a viewer gap found in competitors' comments (`scripts/comment_gaps.py`).
  Only ideas above 8.0 are scripted (`scriptwriter` agent) or produced; scores are never edited or rounded up.
- **Series:** every video belongs to one of the 3 recurring series in `brand-guidelines.md` (The Dr. Byte Files,
  Ask Dr. Byte, Session N) and follows its fixed structure and title pattern.
- **Self-improvement (`/review [period]`):** reads the channel's stats (Composio YouTube, read-only), finds what
  worked against the channel's own median, and saves lessons to the Memory MCP (`.mcp.json`) and
  `memory/insights.md`. `/autopilot`, `/analyze` and `prompt-architect` read `memory/insights.md` first.
- **Voice:** `scripts/voiceover.py`. Dr. Byte's voice: en-US-BrianMultilingualNeural, -6Hz (Maria's choice, 15.12.2026), now at **+15%** speed
  for Shorts (Maria, 21.12.2026) with every pause cut out (gaps between words kept at 0.10 s, word timings re-synced).
  If `ELEVENLABS_API_KEY` is set in the environment, ElevenLabs is used instead (free tier only, Maria sets the key herself;
  any error falls back to edge-tts). No other paid TTS. Scripts flow like speech, few full stops.
- **Upload:** `/autopilot` uploads the main video and the Shorts as **Private** (or scheduled), never public
  (exception: the daily Short under the standing OK above),
  through `youtube-uploader-mcp` when it is connected, otherwise through the Composio YouTube connection.
  Making a video public still needs Maria's explicit OK #2. Every run is logged in `logs/`.
- **Comments:** `scripts/comments_dub.py comments` builds a reply sheet; replies are posted only after Maria
  approves the exact words. Dubbing: `scripts/comments_dub.py dub` (edge-tts).
- **Competitors (`/analyze [channel or topic]`):** free research of top channels via the `competitor-analyst`
  agent and `scripts/competitors.py` (yt-dlp listing, Composio YouTube read tools for exact views). It finds
  outliers (views vs the channel's own median), studies hook, title psychology, pacing and emotion, and
  returns 5 original Dr. Byte ideas. Patterns only: never copy titles, lines, ideas or footage. Data in `competitors/`.
- **Remotion (free):** `my-video/` holds the reusable Short template (`DrByteShort`, 1080x1920, 30 fps: Hormozi-style captions,
  Ken Burns on every shot, shake on the hook, SFX on cuts). `python3 scripts/remotion_short.py videos/<slug>` renders it
  from `words.json` + `broll.json`; renders locally with the pre-installed Chromium (about 2 min for 20 s).
- **Dr. Byte Studio (`dr-byte-studio/`, 21.12.2026):** automatic 45-minute film pipeline (6 acts) built from headless `claude -p` calls:
  `python3 dr-byte-studio/produce_movie.py --topic "..."` (agents in `agents/`, canon in `dr_byte_canon.md`, resumable with `--resume`,
  `--dry-run` shows the plan). It uses a lot of Claude usage (6 sonnet acts + haiku steps), so start it only after Maria says go and the
  topic passed the >8/10 score gate. `assemble_video.py` joins assets/ into a 1080p 24 fps film. Nothing is uploaded by it.
- **Cloud build (iPad, 23.12.2026):** `.github/workflows/build_video.yml` (Actions -> Run workflow) runs `dr-byte-studio/generate_media.py`
  (edge-tts voice `en-US-AndrewMultilingualNeural` at Maria's request, Pollinations.ai AI images, no stock) and `assemble_video.py`
  (FFmpeg: zoom/pan, shake, grain, audio-reactive pulse on Dr. Byte, subtitles, logo bottom right) and attaches the mp4 as an Artifact.
  Free Pollinations tier = 1 image / 45 s, so shots share images (`--max-images`). Needs the workflow file on `main`.
- **Daily viral Shorts (23.12.2026):** `.github/workflows/daily_viral_shorts.yml` (07:00 UTC + manual) runs `dr-byte-studio/viral_spy.py`
  (yt-dlp over `competitors.txt` -> Top-15 by outlier score -> Claude haiku -> 5 original concepts in `viral_brief.json`),
  `shorts_factory.py` (5 Shorts 24-28 s, Andrew +6%, 12 Pollinations images each, anti-swipe hook, FFmpeg) and `youtube_uploader.py`
  (private + `publishAt` at +2/6/10/14/18 h; Shorts that fail a quality gate stay local). Secrets are set by Maria in GitHub.
  **Note:** this is 5 scheduled Shorts/day by Maria's explicit request (23.12.2026) and overrides the old "1 public Short per day"
  limit for this workflow only; it also overlaps with the 13:43 daily task, so keep only one of them active.
- Tests: `python -m unittest scripts/test_autopilot.py scripts/test_voice.py scripts/test_yt_upload.py`.

## Web Studio (`web-studio/`)
Websites and web apps for clients, free tools only. Details: `web-studio/README.md`.
- **Stack:** every site or app uses Next.js (App Router, TypeScript), Tailwind CSS and shadcn/ui.
  New projects start from `web-studio/scripts/new-site.sh <slug> [locale]` (copy of `web-studio/template/`).
  UI parts come from the `shadcn` MCP / CLI; no other UI kit without asking.
- **Mobile-first:** design for iPhone first (375-430 px, safe areas, tap targets >= 44 px, no horizontal
  scroll), then scale up with `sm:`/`lg:`. Fast: static where possible, `next/image`, `next/font`, no heavy libraries.
- **SEO in every page:** title, meta description, canonical, Open Graph, one `<h1>`, `sitemap.ts`, `robots.ts`,
  JSON-LD where it fits, correct `<html lang>`.
- **Switzerland:** for Swiss clients `lang="de-CH"` (or fr-CH / it-CH), Swiss German spelling (ss, never ß),
  quotes «...», numbers 1'234.50, prices `CHF` (`src/lib/swiss.ts`).
- **QA before delivery (mandatory):** build, start, run `web-studio/scripts/visual-check.mjs` (iPhone 15,
  iPhone SE, desktop) or the `playwright` MCP, look at every screenshot myself, fix all errors, and only then
  show Maria the site with the screenshots. Never deliver a site that has not passed this check.
- **Hosting:** live demos on the free tiers of Vercel or Cloudflare Pages, only when Maria asks; tokens only
  as environment network secrets. Client content, logos and photos only from the client or free licences.

## Swiss agency business tools
- `agency-site/`: our own portfolio site (de-CH, Swiss design, packages in CHF, nDSG privacy policy, Impressum,
  Cal.com slot). Content only in `agency-site/src/lib/content.ts`; never invent case studies, clients or reviews.
- `/offer [client] [CHF]` (`.claude/commands/offer.md`): Offerte + Auftragsbestätigung in de-CH / fr-CH / it-CH,
  Markdown + PDF via `scripts/swiss_docs.py`.
- `/followup [days]` (`.claude/commands/followup.md`): due leads from `clients/swiss-leads.csv`
  (`scripts/followup.py`), polite drafts only, max 2 reminders, no fake urgency.
- `/anschreiben [job ad]` (`.claude/commands/anschreiben.md`): job cover letter in the ad's language (Swiss German: ss),
  only real facts from `bewerbungen/profil.json`, always passed through the `humanizer` skill, Markdown + PDF
  (`scripts/anschreiben_pdf.py`). `bewerbungen/` is gitignored; nothing is sent, Maria sends it herself.
- `scripts/swiss_invoice.py`: invoice PDF with Swiss QR-bill (qrbill + reportlab), MWST/UID, 5-Rappen rounding.
- `clients/` holds client data and is **gitignored** (public repo): only `*.example.*` and README are committed.
  Sender data in `clients/agency.json`. Nothing is ever sent to a client without Maria's explicit OK.
- Tests: `python -m unittest scripts/test_swiss.py`.

## Rules for Shorts: scripts and visual prompts (Maria, 21.12.2026)
- **Script:** strictly 18-25 seconds of finished voice. It starts IMMEDIATELY with a shocking or odd hook (0-2 s), no
  greeting, no intro. It gives value fast with no filler words, opens its one loop in the first 3 s, closes it at the
  end, and **ends with a seamless loop**: the last line flows straight back into the first line. Shorts get no
  End-Screen Bridge and no goodbye (the bridge stays in the long episodes).
- **Visual prompts and B-roll queries:** no generic or cliche AI prompts ("vibrant, 4k, masterpiece, ultra detailed" are
  banned). Every visual prompt names (1) a specific subject that stops the scroll (a pattern interrupt, not a stock
  scene), (2) dramatic lighting (say where it comes from), (3) high contrast, (4) one clean central object. Stock queries
  follow the same idea: concrete object plus mood ("phone screen glowing hand", not "technology"). No readable faces
  under captions, and real people in stock clips are never labelled as scammer or victim.
- **Edit:** vertical 1080x1920 at 30 fps, a new shot about every 2 seconds, slow zoom/pan on every shot, light camera shake
  on the hook, word-by-word captions with the spoken word in yellow, whoosh on every cut and pop on every label.
  Built with the Remotion template (`my-video/src/short`, `scripts/remotion_short.py`), then `scripts/audio_mix.py`.

## Other projects (separate sessions, not in this branch)
- Clement's Bar Academy: repo `Clements-Bar-Academy/academy` (its own CLAUDE.md). Recipe drafts (`ricette/`) and
  the cocktail photo tools moved there on 16.12.2026.
- Clement's Bar Shop: orphan branch `clements-shop` of this repo (its own CLAUDE.md).
- Sergio appears in no videos.

## Status (16.12.2026) – read this first in a new session
Repo `maraki102/dr.byte`, work branch `claude/dr-byte-shorts-seedance-gy55wk`, always fast-forwarded to `main`.
Channel @dr.byte_official (UC7ud3lkBWj_VaKBvpiAXVEg); Composio YouTube connection `youtube_dazy-raad`.

Done
- Free pipeline: `/autopilot`, `/analyze`, `/review`; agents competitor-analyst, prompt-architect, scriptwriter.
- Topic score gate > 8/10 (`scripts/topic_score.py`, 5 criteria) + competitor comment gaps (`scripts/comment_gaps.py`).
  First run on the plan: gift cards 8.9 and new-phone setup 8.8 pass; fake shops 7.1, Christmas lights 4.3,
  "hi mum" 4.1 dropped (`trends/2026-12-16-plan-check-scores.md`).
- Voice Brian (edge-tts, fixed), B-roll Pixabay/Wikimedia (`scripts/broll.py`), FLUX + Wan/LTX hook shot,
  idle Dr. Byte clip `shorts/ref/dr-byte-idle.mp4`, audio mix, social pack, sample Short "Package Panic".
- Plans: `shorts/PLAN-2026-12-16-to-25.md` (daily Shorts), `videos/PLAN-LONG-SATURDAYS.md` (10 Saturday episodes).
- Scheduled tasks: daily Short `trig_01KEe1E7XCV2dSxoC4zfNrjj` (13:43 Zurich, public 18:00 if all gates pass),
  Saturday episode `trig_01Xvaf3cdZhWrMaFTbAoiWi1` (09:47 Zurich, public 19:00). Old trig_01QcsBypbmUTf5pEQRE5sPGU off.
- Environment "Default" has PIXABAY_API_KEY and HF_TOKEN; setup script installs the pinned tools + Composio CLI.

Next steps
1. Unattended upload (16.12): `scripts/composio_upload.py` uploads through the Composio MCP endpoint
   (connect.composio.dev, allowed) with the `ck_` key in `COMPOSIO_USER_API_KEY`, to the default Composio YouTube
   account (checked: it owns UC7ud3lkBWj_VaKBvpiAXVEg). `--publish-at 18:00` lets YouTube publish it (Maria confirmed
   16.12: scheduled tasks go public automatically when all gates pass, Short 18:00, Saturday 19:00; failed gate = private).
   Dry run passed; the first real upload is the daily run of 16.12 - check its log. The CLI does NOT accept the `ck_` key.
   Alternative without Composio: `scripts/yt_upload.py` (Google API; env `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, renew with `scripts/yt_auth.py`).
2. Check `logs/` after the first daily run and the first Saturday run (19.12); fix what failed.
3. LatentSync lip sync (`scripts/lipsync.py`) untested – free ZeroGPU quota was used up.
4. Re-score "Mom, it's me" with other search phrasings before dropping it.

## LOCKED VIRAL TEMPLATE for every Short (Maria, 25.12.2026 - permanent, overrides older Shorts rules above)
Full text in `dr-byte-studio/dr_byte_canon.md`, numbers and checks in `dr-byte-studio/viral_template.py`: (1) shock hook 0.0-1.5 s, extreme close-up proof, never Dr. Byte's face,
`sub_drop.wav` + fast zoom, first line max 8 words; (2) 9 blocks of 3.0 s, each with a new reveal + new angle + whoosh/sub_drop, Dr. Byte from 3.0 s (beats 2, 4, 6, 8);
(3) seamless loop: last line no full stop, ends on a dash, first line continues it; never subscribe/follow/thanks; (4) title = curiosity question, "?" and max 52 characters
(hard check in `youtube_uploader.py`); (5) fixed ARRI/Cooke/teal-amber/35mm/chiaroscuro `--ar 9:16` prompt suffix, captions 2-3 words white bold black shadow at Y = 68 %.
Shorts have no catchphrase ("Case closed." stays in the long films). A Short that breaks a rule gets status `needs_review` and is not uploaded.

## Security check with NVIDIA SkillSpector (Maria, 31.12.2026)
- Every NEW or changed skill, agent, command, plugin or downloaded script/tool is scanned with SkillSpector BEFORE it is used or committed:
  `scripts/skillcheck.sh <path>` (no path = all skills, agents and commands of this repo). Install: `pip install skillspector`
  (NVIDIA/skillspector, Apache-2.0; static checks need no API key). A High/Critical finding blocks use until Maria decides.
- Note: SkillSpector misses non-English text and hidden image content, so it complements, not replaces, reading the code.
- **`watch` skill (checked with SkillSpector, 31.12.2026):** never used with the Gemini engine (it uploads local videos to Google) and no `GEMINI_API_KEY`
  is ever set for it; only local engines (e.g. WhisperX). `youtube` skill: checked, no real problem (the credential findings are its normal API-key lookup).
- **Remotion skills (installed 31.12.2026 from remotion-dev/skills, checked with SkillSpector):** `.claude/skills/remotion-*` (13 skills, `remotion-maps` left out: not needed). Findings were only Mapbox-token docs and incomplete-coverage notes, no real problem. Use them for `my-video/` (Remotion Shorts template).
- **`frontend-design` skill (installed 31.12.2026, checked with SkillSpector):** `.claude/skills/frontend-design` (Anthropic's design guidance for UI). One HIGH finding (anti-refusal) is a false alarm: it is the line about writing clear error messages.
- **`canvas-design` and `algorithmic-art` skills (installed 31.12.2026, Anthropic's example skills, checked with SkillSpector):** `.claude/skills/canvas-design` (posters/visual art, bundles OFL fonts, 5.6 MB) and `.claude/skills/algorithmic-art` (p5.js generative art). `canvas-design`: no findings. `algorithmic-art`: one HIGH (AE1) only because its JS template could not be fully inspected; I read it, it loads p5.js from cdnjs and Google Fonts, nothing else.
- **`ai-video-generation` skill (inference.sh, installed 31.12.2026, checked with SkillSpector):** `.claude/skills/ai-video-generation` is only a text guide for the `maku` CLI (Veo, Kling, Seedance ... models). SkillSpector: 10 MEDIUM findings, all "remote package install" because the text suggests `npx skills add ...` for other skills; nothing else. **It is PAID cloud generation:** needs the `maku` CLI plus a login, which is NOT installed. Never install the CLI, never run the suggested `npx skills add` lines, and never generate anything with it without Maria's OK on the credits first (project rule: ask before paid credits). Her Google Flow clips stay the main way to make cinematic shots.
