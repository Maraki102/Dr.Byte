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
