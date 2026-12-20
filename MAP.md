# MAP – which file controls what (read this FIRST, then open only the one file you need)

| Topic | File |
|---|---|
| Project rules, status | `CLAUDE.md` |
| Daily Short pipeline (steps, gates) | `.claude/commands/autopilot.md` |
| Competitor research / self-review | `.claude/commands/analyze.md`, `review.md` |
| Dr. Byte voice and style | `.claude/youtube/voice.md`, `brand-guidelines.md` |
| Show format / character | `shorts/FORMULA.md`, `shorts/DR-BYTE-BIBLE.md` |
| Plans | `shorts/PLAN-*.md`, `videos/PLAN-LONG-SATURDAYS.md`, `shorts/MASTER-PLAN-90-DAYS.md` |
| Video catalog (end-screen bridge) | `videos/CATALOG.md` |
| Subagents | `.claude/agents/*.md` |
| Secret-scan commit hook | `.claude/hooks/pre-commit-secrets.sh`, `.claude/settings.json` |
| MCP servers | `.mcp.json` |
| Shorts template (Remotion) | `my-video/src/ShortTemplate.tsx`, `Root.tsx`; props example `videos/test-fake-shop/props.json` |
| Scripts: voice, B-roll, FLUX, LTX, lipsync, audio, social, scoring | `scripts/*.py` (tests: `scripts/test_autopilot.py`) |
| Prompts for images/clips | `prompt-vault/`, `prompts/` |
| Output per video | `videos/<slug>/`, `shorts/<slug>/`, `thumbnails/` |
| Trends, competitors, lessons | `trends/`, `competitors/`, `memory/insights.md` |
| Logs | `logs/` |
| Websites / e-shops | other repos (Academy: `/home/user/academy/MAP.md`) |
