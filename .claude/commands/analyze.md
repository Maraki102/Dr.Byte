---
description: Free competitor research - find outlier videos of top channels and turn their patterns into 5 original Dr. Byte video ideas
argument-hint: "[channel URL / @handle, or a topic]"
---

Target: $ARGUMENTS

If the target is empty, ask Maria for a channel or a topic and stop.

1. Delegate to the `competitor-analyst` agent (Agent tool, subagent_type `competitor-analyst`) with
   the target. For a topic, it finds 3-5 of the biggest channels in that niche first. It follows its
   free data path (`scripts/competitors.py`, yt-dlp, Composio YouTube read tools on Maria's own
   connection) and its hard rule: patterns only, nothing copied.
2. When it returns, read `competitors/<...>/<date>-analysis.md` and check every idea against the rule
   "would anyone say this is their video?" and against `.claude/youtube/voice.md`. Rewrite or drop any
   idea that fails. Check that every number shown comes from the data files.
3. Reply to Maria in Greek, short:
   - which channels were analysed and what the data could not show (e.g. hook text blocked);
   - the 3 strongest recipes, one line each;
   - **5 ready, original Dr. Byte video ideas**: title, first-second hook (English, Dr. Byte voice),
     the diagnosis in one line, thumbnail text, and the recipe it uses.
   - offer: "Θες να τρέξω `/autopilot` με την ιδέα Χ;"
4. Log the run in `logs/<date>-analyze-<slug>.md` (target, files written, gaps). Commit and push the
   `competitors/` and `logs/` files.

Nothing paid, nothing published. Paid lookups (vidIQ, scraper APIs) only after Maria says yes to the price.
