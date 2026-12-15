#!/usr/bin/env bash
# Playwright MCP: uses the pre-installed Chromium in the cloud container if present.
args=(--headless --isolated --output-dir "${CLAUDE_PROJECT_DIR:-$PWD}/web-studio/qa")
[ -x /opt/pw-browsers/chromium ] && args+=(--browser chromium --executable-path /opt/pw-browsers/chromium)
exec npx -y @playwright/mcp@0.0.87 "${args[@]}" "$@"
