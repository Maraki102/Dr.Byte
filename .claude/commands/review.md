---
description: Self-improvement loop - read Dr. Byte's video stats (views, likes, comments, retention, CTR when available), find what worked, and save the lessons to memory
argument-hint: "[period, e.g. 28d (default) / 90d / since 2026-12-01]"
---

Period: $ARGUMENTS (default: last 28 days). Answer Maria in Greek, short. Read-only: change nothing on
the channel. Never invent a number; anything the data does not show is reported as missing.

## 1. Collect (free, read-only)
1. Video list: `videos/CATALOG.md`; refresh it first if it looks stale (its header has the free
   `yt-dlp --flat-playlist` command; add new videos, keep the columns).
2. Per-video stats with the Composio YouTube connection (Maria's own, free API quota):
   `YOUTUBE_QUERY_ANALYTICS` with `ids=channel==MINE`, `dimensions=video`, the period's dates and
   metrics `views,likes,comments,shares,subscribersGained,averageViewDuration,averageViewPercentage,estimatedMinutesWatched`,
   sorted by `-views`; then `YOUTUBE_GET_VIDEO_DETAILS_BATCH` (part `snippet,statistics,contentDetails`)
   for titles, publish dates and lengths. Load each tool's schema before calling it.
3. CTR / impressions: request `impressions` and `impressionsClickThroughRate` too. If the API refuses
   them (it often does), say so and ask Maria to paste the CTR column from YouTube Studio
   (Analytics → Content → Impressions click-through rate); continue without it.
4. If Composio fails (quota, 403), fall back to public numbers from `yt-dlp --flat-playlist`
   (views of long videos only) and say which numbers are missing.
5. Save the raw data to `logs/review-<date>.json`.

## 2. Analyse
- Rank by what each video did against the channel's own median **of the same kind** (Shorts vs long),
  as in `scripts/competitors.py` (`find_outliers`); engagement = (likes + comments + shares) / views.
- For the top 3 and bottom 3, compare: series (`brand-guidelines.md`), hook type, title pattern,
  length, topic, upload weekday/hour, thumbnail style, whether it had open loops / an end-screen bridge.
- Apply the rules of `shorts/MASTER-PLAN-90-DAYS.md` §6: retention < 50% → shorter; shares > 1% →
  three more on that topic; a topic that failed twice → drop it.
- Only conclusions with at least 2 supporting videos count as lessons; single cases are "to test".

## 3. Remember
1. Memory MCP (`memory` server, project `.mcp.json`) when it is connected:
   - entity `Dr.Byte channel` (type `channel`) - add observations like
     "2026-12-15: Shorts with a question title averaged 2.1x median views (4 videos)".
   - one entity per series (`The Dr. Byte Files`, `Ask Dr. Byte`, `Session N`, type `series`) and per
     winning pattern (type `pattern`), with `create_relations` (pattern `works_for` series).
   - Search first (`search_nodes`) and add to existing entities instead of making duplicates.
2. Always also append the same lessons, dated, to `memory/insights.md` (readable, kept in git, and the
   source of truth if the MCP is not connected). Keep a "Current rules" section at the top: the 5-10
   lessons that hold right now; move lessons that stopped holding to "Retired".
3. `/autopilot`, `/analyze` and the prompt architect read `memory/insights.md` before they start.

## 4. Report to Maria
- Top 3 and bottom 3 videos with the numbers that matter (marked where data is missing).
- 3 lessons (what to do more, what to stop) and the next 3 video ideas that use them.
- What she can paste from Studio to make the next review better (CTR, swipe-away rate).
Then log the run in `logs/<date>-review.md`, commit and push.
