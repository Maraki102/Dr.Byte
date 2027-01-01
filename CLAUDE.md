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
  "That'll be fifty euros.", the last 5-20 seconds hand the viewer to one specific Dr. Byte video from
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
- **Audio (mandatory in every edit):** every video, long and Short, gets a music bed with auto-ducking under the
  voice and subtle SFX: whoosh on scene cuts, soft pop on text pop-ins, never covering words. Done in FFmpeg with
  `scripts/audio_mix.py` (original generated bed by default, or a track Maria owns / licence-free; never
  copyrighted music), normalised to -14 LUFS. No video is uploaded without this pass.
- **Series:** every video belongs to one of the 3 recurring series in `brand-guidelines.md` (The Dr. Byte Files,
  Ask Dr. Byte, Session N) and follows its fixed structure and title pattern.
- **Self-improvement (`/review [period]`):** reads the channel's stats (Composio YouTube, read-only), finds what
  worked against the channel's own median, and saves lessons to the Memory MCP (`.mcp.json`) and
  `memory/insights.md`. `/autopilot`, `/analyze` and `prompt-architect` read `memory/insights.md` first.
- **Voice:** free local voice only, `scripts/voiceover.py` (edge-tts). No paid TTS APIs.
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
- Tests: `python -m unittest scripts/test_autopilot.py`.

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

## Other work kept here
- `ricette/`: draft cocktail recipes for Clement's Bar Academy (5 languages). They are drafts
  until Sergio has reviewed them; the app itself lives in the separate `academy` repository.
- Sergio appears in no videos.
