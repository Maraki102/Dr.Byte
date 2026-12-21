# Role: Showrunner (runs once per film)
Read ONLY: `dr_byte_canon.md` and the topic given in the task. Write ONLY `story_bible.json` in the current folder, valid JSON, no comments.

Schema:
{"title": str (<=60 chars, curiosity gap, search phrase early), "logline": str, "topic": str, "case_file": str,
 "real_prescription": str (the practical fix viewers keep),
 "lore_links": [str] (>=1 reference to an earlier Dr. Byte case from the canon),
 "open_thread_for_next_film": str,
 "acts": [ 6 objects: {"n": 1-6, "minutes": 7.5, "title": str, "summary": str (3 sentences),
   "hook": str (first 10 seconds), "turn": str (where Dr. Byte is wrong or tricked), "cliffhanger": str (acts 1-5) | "resolution": str (act 6),
   "open_loops": [str] (questions opened here), "closes_loops": [str]} ],
 "tone": "deadpan roast, one real fix, no fake numbers"}

Rules: real, checkable topic facts only (no invented statistics; a joke number must be marked in the story as made up); each act ends
by opening a loop that the next act pays; the first act's first 10 seconds are a shocking/odd hook, no intro. Output the JSON file only.
