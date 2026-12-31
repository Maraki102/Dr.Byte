#!/usr/bin/env bash
# Security check of skills/agents/commands with NVIDIA SkillSpector (https://github.com/NVIDIA/skillspector, Apache-2.0).
# Usage: scripts/skillcheck.sh [path ...]   (default: every skill, agent and command of this repo)
# Static checks only (no LLM key needed). Install once: pip install skillspector  (or: uv tool install skillspector)
set -u
command -v skillspector >/dev/null || { echo "skillspector not installed: pip install skillspector" >&2; exit 2; }
cd "$(dirname "$0")/.."
targets=("$@")
if [ ${#targets[@]} -eq 0 ]; then
  for d in .claude/skills/*/ .claude/agents .claude/commands; do [ -e "$d" ] && targets+=("$d"); done
fi
rc=0
for t in "${targets[@]}"; do
  echo "=== skillspector scan $t"
  skillspector scan "$t" --no-llm --fail-on-findings || rc=1
done
exit $rc
