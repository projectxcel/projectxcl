#!/bin/bash
# Call a KDF node's RPC: kdf.sh <maker|taker> <method> ['{"json":"params"}']
# Reads the node's RPC password from its MM2.json; never prints it.
set -euo pipefail
role="${1:?maker|taker}"; method="${2:?method}"; params="${3:-{\}}"
case "$role" in maker) port=7783;; taker) port=7784;; *) echo "maker|taker"; exit 1;; esac
python3 - "$role" "$method" "$params" "$port" <<'PY'
import json, sys, urllib.request
role, method, params, port = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), sys.argv[4]
pw = json.load(open(f"/opt/kdf/{role}/MM2.json"))["rpc_password"]
body = {"userpass": pw, "method": method, **params}
if method in ("task::enable_utxo::init",):
    body = {"userpass": pw, "mmrpc": "2.0", "method": method, "params": params}
req = urllib.request.Request(f"http://127.0.0.1:{port}", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
try:
    print(json.dumps(json.load(urllib.request.urlopen(req, timeout=60)), indent=1)[:3000])
except urllib.error.HTTPError as e:
    print(e.code, e.read().decode()[:2000])
PY
