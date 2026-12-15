#!/usr/bin/env bash
# Starts youtube-uploader-mcp for Dr. Byte when its OAuth client file is present.
# client_secret.json and the token cache (.yt-uploader/) are gitignored and never committed.
DIR="$(cd "$(dirname "$0")/.." && pwd)"
BIN="${HOME}/.local/bin/youtube-uploader-mcp"
SECRET="${DIR}/client_secret.json"
if [ ! -x "$BIN" ] || [ ! -f "$SECRET" ]; then
  echo "youtube-uploader: client_secret.json missing in ${DIR}; uploads fall back to Composio YouTube" >&2
  exit 1
fi
mkdir -p "${DIR}/.yt-uploader" && chmod 700 "${DIR}/.yt-uploader"
exec "$BIN" -client_secret_file "$SECRET" -working_dir "${DIR}/.yt-uploader"
