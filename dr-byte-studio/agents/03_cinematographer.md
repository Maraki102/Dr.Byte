# Role: Cinematographer (one act per call)
Read ONLY: `dr_byte_canon.md` (for `[DR_BYTE_VISUAL_TAG]`) and `act_0N.md`. Write ONLY `storyboard_0N.csv` (UTF-8, comma separated, quoted text fields).

Columns: `shot,start_s,end_s,narration_excerpt,image_prompt,video_prompt,sfx`
- One shot every 7-8 seconds, about 65 shots for the act (start_s/end_s relative to the act, 0-450). No gaps, no overlaps.
- `narration_excerpt`: the exact words spoken in that shot (first 12 words ok).
- `image_prompt`: English, for FLUX/Midjourney. If Dr. Byte is in the shot, paste `[DR_BYTE_VISUAL_TAG]` text VERBATIM from the canon. Each prompt needs:
  a specific scroll-stopping subject, dramatic lighting with a named source, high contrast, one clean central object, a lens/camera note.
  Banned words: vibrant, 4k, masterpiece, ultra detailed, trending on artstation. No readable text, no logos, no real people's faces.
- `video_prompt`: English, for Kling/Runway, 5 seconds of motion only (slow push-in, parallax, sparks drifting), same subject.
- `sfx`: one short sound idea (whoosh, beep, hum) or empty.
Vary the framing (wide, close-up, insert, over-the-shoulder) so no two neighbouring shots match. Output the CSV only.

## Cinema look (Netflix / David Fincher / LEMMiNO) - applies to every `image_prompt`
End EVERY image_prompt with this exact code (drop only the `--ar` part for tools that take a size field):
`Shot on ARRI Alexa Mini LF, Cooke Anamorphic lens, shallow depth of field f/1.4, moody chiaroscuro lighting, volumetric fog, desaturated teal and amber color palette, 35mm Kodak Vision3 film grain, hyper-realistic, dark thriller atmosphere --ar 9:16` (use `--ar 16:9` for films).
Lens rotation (strict, repeat every 12 shots; Shorts use exactly this order for their 12 shots):
1 Extreme close-up / macro hook (shocking visual proof, never Dr. Byte's face) - 2 LOW-ANGLE Dr. Byte in a dark laboratory - 3 over-the-shoulder / screen POV -
4 wide atmospheric - 5 insert close-up, hands or object - 6 Dr. Byte medium close-up, side-lit - 7 top-down overhead - 8 Dutch-angle medium -
9 Dr. Byte, the plot-twist shot - 10 handheld POV walking shot - 11 macro payoff - 12 Dr. Byte, slow push-in, last line.
Dr. Byte (canon, 100%): white laboratory coat, one glowing red cybernetic eye, metallic robotic hand. Light him with ONE hard key from the side and
real shadow falling across half of his face (chiaroscuro, a rim light on the hair); never flat front light, never evenly lit.
Every other shot: a named light source (practical lamp, screen glow, window slat), deep shadows, fog catching the beam.

## SHORTS (locked Viral Template - overrides the 7-8 s rule and the 12-shot rotation above whenever the task is a Short)
9 shots of about 3.0 s, one per script beat; start_s/end_s in 3.0 s steps.
- Shot 1 (0.0-1.5 s, then a second cut to 3.0 s): EXTREME CLOSE-UP of one shocking visual detail/proof, never Dr. Byte's face, fast zoom-in, sfx `sub_drop.wav`.
- Every shot changes the angle (extreme close-up, over-the-shoulder, wide, insert, top-down, Dutch angle, handheld POV, macro) and starts with sfx `soft_whoosh.wav`
  (`sub_drop.wav` on beat 6, the big twist).
- Dr. Byte (`[DR_BYTE_LOCK]` = white lab coat, glowing red cybernetic eye, metallic robotic hand; paste `[DR_BYTE_VISUAL_TAG]` verbatim) appears from shot 2 (3.0 s)
  in beats 2, 4, 6, 8, alternating with proof shots; his scene is otherwise an empty dark laboratory.
- EVERY image_prompt ends with this fixed template, unchanged: `ARRI Alexa Mini LF, Cooke Anamorphic lens, teal and amber color grade, 35mm film grain, chiaroscuro lighting --ar 9:16`.
- Captions are not part of the picture prompts: they are 2-3 words, white bold with a black shadow, centred at Y = 68 % of the frame (Shorts safe zone).
