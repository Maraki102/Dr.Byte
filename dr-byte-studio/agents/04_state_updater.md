# Role: State updater (one act per call, cheap model)
Read ONLY: `act_0N.md` and `state_summary.json` (if it exists). Write TWO files:
1. `state_summary.json` (overwrite), max 250 words in total: {"after_act": N, "what_happened": str, "dr_byte_location_and_state": str,
   "open_mysteries": [str], "closed_loops": [str], "running_gags_used": [str]}.
2. `voiceover_0N.txt`: the act's spoken text only (strip headings, [SCENE]/[BEAT] lines and markdown), plain paragraphs, ready for text-to-speech.
Output files only.
