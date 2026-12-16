---
description: Three ready-to-copy viral prompts for one idea and one target model (FLUX, Wan 2.2, LTX-2.3, Veo, Sora, YouTube thumbnail, 3D Pixar look) - prompts only, nothing is generated
---

# /viral-prompt $ARGUMENTS

Turn **$ARGUMENTS** (an idea plus the target, e.g. "Dr. Byte finds 47 subscriptions - YouTube Thumbnail",
"phone buzzing at 2 AM - Wan 2.2 Video", "Dr. Byte as a toy doctor - 3D Pixar") into exactly **3** top prompts,
ready to copy. Answer Maria in Greek, short; the prompts themselves stay in English.

Rules
- Prompts only: never run a generator, render, upload or anything that costs credits; no video or image files.
- If the idea or the target is missing, ask once for the missing part, then go on.
- Original work only: no other creators' characters, styles "in the style of <name>", logos, real people or
  real brands. "3D Pixar" means a generic stylised 3D animated-film look; the prompt never names Pixar/Disney.
- Dr. Byte in a prompt = the character lock from `prompt-vault/README.md`, pasted verbatim. FLUX never draws
  Dr. Byte himself for the autopilot (he comes from the reference image); here he may appear only if Maria asks.
- No fake numbers or fake urgency in any on-image text.

Steps
1. Read `memory/insights.md`, `prompt-vault/README.md` and `prompt-vault/library.md` (reuse wording that worked).
2. Call the `prompt-architect` agent (Agent tool, subagent_type `prompt-architect`) with the idea, the target
   model and this brief: "Return exactly 3 distinct prompts (different hook angle each: e.g. shock, curiosity,
   recognition), each in the target model's shape below, plus a separate negative prompt. Write them to
   `prompt-vault/viral/<date>-<slug>.md`. Do not generate anything."
3. Shape per target (the agent follows it):
   - **FLUX (image) / YouTube Thumbnail:** one dense paragraph, most important first; aspect ratio
     (16:9 thumbnail 1280x720 / 9:16 1080x1920); empty space for 2-5 words of text (thumbnail: left 55%);
     subject + one strong emotion, lens + aperture, key/fill/rim light, colour contrast that survives phone size.
     FLUX has no negative-prompt field: put the "avoid" list as a closing line and also as a separate block.
   - **Wan 2.2 (image-to-video / text-to-video, 3-5 s):** start frame description, ONE camera move with speed,
     subject action with timing, light, style; separate negative prompt (Wan uses one).
   - **LTX-2.3 (5 s):** short and concrete, present tense, camera move + action + light in 2-4 sentences;
     separate negative prompt.
   - **Veo / Sora (up to 8-10 s):** shot-by-shot with seconds, one camera move per shot, the reveal beat,
     audio cue; spoken words never in the visual prompt; avoid-list as a closing line.
   - **3D Pixar-like look:** stylised 3D animated-film look (soft subsurface skin, rounded shapes, big
     expressive eyes, warm bounce light), no brand names.
4. Every prompt contains, labelled: **Composition**, **Camera / lens**, **Lighting**, **Camera movement**
   (video; for stills "static, <lens>"), **Psychological hook** (what stops the thumb in the first second and why),
   **Negative prompt**.
5. Show Maria in the chat: the 3 prompts as copy-ready code blocks (prompt, then its negative prompt), each
   with a one-line Greek note on the hook and which to try first. Nothing else is produced.
6. If Maria says one worked, add it to `prompt-vault/library.md` with the target model and the date.
