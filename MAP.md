# MAP.md – which file controls what (read this FIRST, then open only the one file you must change)

| Thing | File |
|---|---|
| Voice / tone rules | `.claude/youtube/voice.md` |
| Short format | `shorts/FORMULA.md`; character: `shorts/DR-BYTE-BIBLE.md` |
| 90-day plan / daily topics | `shorts/MASTER-PLAN-90-DAYS.md`, `shorts/PLAN-2026-12-16-to-25.md` |
| Saturday long episodes | `videos/PLAN-LONG-SATURDAYS.md`; all videos: `videos/CATALOG.md` |
| Series structure, brand | `brand-guidelines.md` |
| Daily pipeline (steps, gates) | `.claude/commands/autopilot.md` |
| Competitor research / channel review | `.claude/commands/analyze.md`, `.claude/commands/review.md` |
| Agents (scriptwriter, prompt-architect, competitor-analyst) | `.claude/agents/*.md` |
| YouTube skills (SEO, package, shorts) | `.claude/skills/yt-*/` |
| Topic score gate | `scripts/topic_score.py`, `scripts/comment_gaps.py` |
| Voiceover (Brian, fixed) | `scripts/voiceover.py` |
| Shorts render + captions | `scripts/make_shorts.py`, `scripts/audio_mix.py` |
| B-roll / hook shot / lip sync | `scripts/broll.py`, `scripts/flux_image.py`, `scripts/ltx_clip.py`, `scripts/lipsync.py` |
| Thumbnails | `scripts/thumbnail.py`, `thumbnails/` |
| Social text pack | `scripts/social_pack.py` -> `shorts/<slug>/social.*` |
| Upload (Composio / MCP) | `scripts/yt_uploader_mcp.sh`, `scripts/ytlib.py` |
| Prompts for images/clips | `prompt-vault/` (approved: `library.md`) |
| Lessons learned | `memory/insights.md` |
| Run logs | `logs/` |
| Tests | `python -m unittest scripts/test_autopilot.py` |

Not here: Clement's Bar Shop = branch `clements-shop` (own MAP.md); Academy = repo `Clements-Bar-Academy/academy`.
Rule: for any fix, read this map, then open ONLY the listed file. Update it when files move (max 30 lines).
