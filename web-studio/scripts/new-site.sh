#!/usr/bin/env bash
# Create a new site from the studio template: web-studio/new-site.sh <slug> [locale]
set -euo pipefail
slug="${1:?usage: new-site.sh <slug> [locale, default de-CH]}"
locale="${2:-de-CH}"
root="$(cd "$(dirname "$0")/.." && pwd)"
dest="$root/sites/$slug"
[ -e "$dest" ] && { echo "exists: $dest"; exit 1; }
mkdir -p "$root/sites"
mkdir -p "$dest" && tar -C "$root/template" --exclude node_modules --exclude .next -cf - . | tar -C "$dest" -xf -
sed -i "s/\"name\": \"template\"/\"name\": \"$slug\"/" "$dest/package.json"
sed -i "s/locale: \"de-CH\"/locale: \"$locale\"/; s/ogLocale: \"de_CH\"/ogLocale: \"${locale/-/_}\"/" "$dest/src/lib/site.ts"
(cd "$dest" && npm install --no-fund --no-audit)
echo "ready: $dest  (npm run dev | npm run build)"
