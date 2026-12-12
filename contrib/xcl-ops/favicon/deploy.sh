#!/bin/bash
# Usage: bash deploy.sh <commit>
set -euo pipefail
C="${1:?commit}"
BASE="https://raw.githubusercontent.com/projectxcel/projectxcl/$C/contrib/xcl-ops/favicon"
TAGS='<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">'
TMP=$(mktemp -d); BK="/root/favicon-backup-$(date +%Y%m%d)"; mkdir -p "$BK"
for f in favicon.ico favicon-32.png icon-192.png apple-touch-icon.png; do curl -fsSL "$BASE/$f" -o "$TMP/$f"; done
for site in pool faucet community pay; do
  R="/var/www/$site"; [ -d "$R" ] || { echo "skip $site (no $R)"; continue; }
  install -m 644 "$TMP"/* "$R"/
  for h in "$R"/*.html; do
    [ -f "$h" ] || continue
    if grep -q 'rel="icon"' "$h"; then echo "$h: already has icon"; continue; fi
    mkdir -p "$BK/$site"; cp -p "$h" "$BK/$site/"
    python3 - "$h" "$TAGS" <<'PY'
import sys,re
p,tags=sys.argv[1],sys.argv[2]; s=open(p).read()
m=re.search(r'</title>',s) or re.search(r'<head[^>]*>',s)
s=s[:m.end()]+tags+s[m.end():] if m else tags+s
open(p,'w').write(s)
PY
    echo "$h: icon added"
  done
done
rm -rf "$TMP"; echo "backups in $BK"
