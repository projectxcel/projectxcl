#!/bin/bash
# Call a KDF node's RPC from inside its container (KDF only accepts some methods from localhost):
#   kdf.sh <maker|taker> <method> ['{"json":"params"}']
# Reads the node's RPC password from its MM2.json; never prints it.
set -euo pipefail
role="${1:?maker|taker|market}"; method="${2:?method}"; params="${3:-{\}}"
case "$role" in maker|taker|market) ;; *) echo "maker|taker|market"; exit 1;; esac
body=$(python3 - "$role" "$method" "$params" <<'PY'
import json, sys
role, method, params = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
pw = json.load(open(f"/opt/kdf/{role}/MM2.json"))["rpc_password"]
print(json.dumps({"userpass": pw, "method": method, **params}))
PY
)
printf '%s' "$body" | docker exec -i "kdf-$role" curl -s --max-time 90 -H 'Content-Type: application/json' --data-binary @- http://127.0.0.1:7783 \
  | python3 -c "import sys,json
raw=sys.stdin.read()
try: print(json.dumps(json.loads(raw), indent=1)[:3000])
except Exception: print(raw[:2000])"
