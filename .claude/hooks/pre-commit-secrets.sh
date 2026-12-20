#!/usr/bin/env bash
# Blocks `git commit` if changes contain .env files or API-key-looking strings.
cmd=$(python3 -c 'import json,sys;print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null)
case "$cmd" in *"git commit"*) ;; *) exit 0;; esac
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
files=$( { git diff --name-only HEAD 2>/dev/null; git diff --cached --name-only; git ls-files --others --exclude-standard; } | sort -u)
bad=$(echo "$files" | grep -E '(^|/)\.env($|\.)|client_secret|\.pem$|\.key$' | grep -v '\.env\.example$')
pat='(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AIza[0-9A-Za-z_-]{35}|eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,}|(api[_-]?key|secret|token|password)["'"'"' ]*[:=]["'"'"' ]*[A-Za-z0-9_\-]{24,})'
hits=$( { git diff HEAD -U0 2>/dev/null; git diff --cached -U0; for f in $(git ls-files --others --exclude-standard); do [ -f "$f" ] && head -c 200000 "$f" | sed 's/^/+/'; done; } | grep -E '^\+' | grep -Ei "$pat" | head -3)
if [ -n "$bad" ] || [ -n "$hits" ]; then
  echo "BLOCKED: possible secret in changes. Files: $bad" >&2
  [ -n "$hits" ] && echo "Suspicious lines (truncated): $(echo "$hits" | cut -c1-60)..." >&2
  echo "Remove the secret or add the file to .gitignore, then retry." >&2
  exit 2
fi
exit 0
