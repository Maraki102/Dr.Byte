# Prompt vault

Every image, thumbnail, clip or animated scene for Dr. Byte starts as a prompt written by the
`prompt-architect` agent and is saved here before anything is generated or rendered.

- `prompt-vault/<slug>/<asset>.md` - prompts for one video (idea, tool, prompt, negative, settings, why).
- `library.md` - prompts that produced results Maria approved; reuse their wording.

## Dr. Byte character lock (paste verbatim whenever he appears)

> Dr. Byte, a stylised 3D animated cartoon scientist-doctor in a high-end animated-feature look: wild
> electrified grey-white hair with small blue sparks, thick grey beard, black rectangular glasses sitting
> crooked, a glowing red cybernetic monocle-eye over his left eye (viewer's right), one human eye wide and
> amused, a sly half-smile, white lab coat with a stethoscope, dark tie with a pattern of 0s and 1s,
> "Dr. Byte" written on the coat pocket, a chrome robotic right hand holding a glowing blue pen.
> Same face and proportions as the reference image.

Reference image: `shorts/ref/dr-byte-reference.jpg` (attach it whenever the tool accepts a reference).

## House look

- Palette: deep navy `#071a45` / near-black `#020611`, electric cyan `#4fd8ff`, warning red `#ff2d3a`
  (the eye), highlight yellow `#FFE600` (text only).
- Light: cool blue ambient, the red eye as a motivated practical light, a cyan rim light on hair and
  shoulders, contrast high but faces readable.
- Texture: clean 3D render, soft volumetric haze, subtle blueprint grid in backgrounds.
- Mood: deadpan clinic. He is calm; the world around him is the joke.

## Tool table (pick by job)

| Job | Tool | Cost |
|---|---|---|
| Thumbnail | `scripts/thumbnail.py` (HTML/CSS) | free |
| Animated scene, captions, motion graphics | HyperFrames / OpenMontage / cinecode | free |
| Photo-real or 3D still | Google Flow (Maria's account) | her plan |
| Moving clip from a still or text (5 s) | LTX via `scripts/ltx_clip.py` (Hugging Face Space) | free (ZeroGPU quota) |
| Generated video clip | Flow/Veo, Higgsfield, Seedance | credits: ask Maria first |
