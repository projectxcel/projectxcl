#!/bin/bash
# Two Komodo DeFi Framework (KDF) nodes for the XCL listing test swap, each in its own
# Docker container on this host: "maker" (sells XCL) and "taker" (pays LTC).
# Usage: bash setup-kdf.sh <commit>
# Each node gets a random wallet passphrase and RPC password in /opt/kdf/<role>/MM2.json (chmod 600).
# Nothing here sends coins or places orders.
set -euo pipefail
C="${1:?commit}"
BASE="https://raw.githubusercontent.com/projectxcel/projectxcl/$C/contrib/xcl-ops/komodo"
K=/opt/kdf; mkdir -p "$K/bin"

# Latest KDF Linux release
if [ ! -x "$K/bin/kdf" ]; then
  URL=$(curl -fsSL https://api.github.com/repos/KomodoPlatform/komodo-defi-framework/releases/latest \
        | python3 -c "import sys,json;a=json.load(sys.stdin)['assets'];print(next(x['browser_download_url'] for x in a if 'linux' in x['name'].lower() and 'x86' in x['name'].lower() and x['name'].endswith('.zip') and 'wasm' not in x['name'].lower()))")
  echo "KDF release: $URL"
  curl -fsSL "$URL" -o /tmp/kdf.zip
  python3 -c "import zipfile;zipfile.ZipFile('/tmp/kdf.zip').extractall('/tmp/kdfzip')"
  BIN=$(find /tmp/kdfzip -type f \( -name kdf -o -name mm2 \) | head -1)
  install -m 755 "$BIN" "$K/bin/kdf"
fi
"$K/bin/kdf" --version 2>/dev/null | head -1 || true

# coins file = Komodo's official list + XCL
curl -fsSL https://raw.githubusercontent.com/KomodoPlatform/coins/master/coins -o /tmp/coins.official
curl -fsSL "$BASE/xcl-coins-entry.json" -o /tmp/xcl-entry.json
python3 - <<'PY'
import json
coins=[c for c in json.load(open('/tmp/coins.official')) if c.get('coin')!='XCL']
coins.append(json.load(open('/tmp/xcl-entry.json')))
json.dump(coins, open('/opt/kdf/coins','w'))
print('coins file:', len(coins), 'entries; LTC present:', any(c['coin']=='LTC' for c in coins))
PY
curl -fsSL https://raw.githubusercontent.com/KomodoPlatform/coins/master/electrums/LTC -o "$K/electrum-LTC.json"
curl -fsSL "$BASE/electrum-XCL.json" -o "$K/electrum-XCL.json"

docker rm -f kdf-maker kdf-taker >/dev/null 2>&1 || true
docker network rm kdfnet >/dev/null 2>&1 || true
docker network create --subnet 172.31.77.0/24 kdfnet >/dev/null
port=7783
for role in maker taker; do
  d="$K/$role"; mkdir -p "$d/db"
  if [ ! -f "$d/MM2.json" ]; then
    python3 - "$d/MM2.json" "$role" <<'PY'
import json, secrets, sys
path, role = sys.argv[1], sys.argv[2]
json.dump({"gui": "xcl-listing-test-" + role, "netid": 6133, "rpcip": "0.0.0.0", "rpcport": 7783,
           "rpc_password": "Xcl" + secrets.token_hex(16) + "!", "passphrase": secrets.token_hex(32),
           "dbdir": "/kdf/db", "allow_weak_password": False, "i_am_seed": False},
          open(path, "w"), indent=2)
PY
    chmod 600 "$d/MM2.json"
  fi
  # private two-node network: maker is the seed, taker connects to it (KDF 3.x: netid 6133)
  python3 - "$d/MM2.json" "$role" <<'PY'
import json, sys
path, role = sys.argv[1], sys.argv[2]
c = json.load(open(path)); c["netid"] = 6133
if role == "maker":
    c["i_am_seed"] = True; c["is_bootstrap_node"] = True; c.pop("seednodes", None)
else:
    c["i_am_seed"] = False; c.pop("is_bootstrap_node", None); c["seednodes"] = ["172.31.77.2"]
json.dump(c, open(path, "w"), indent=2)
PY
  cp "$K/coins" "$d/coins"
  docker rm -f "kdf-$role" >/dev/null 2>&1 || true
  ip=172.31.77.$([ "$role" = maker ] && echo 2 || echo 3)
  docker run -d --name "kdf-$role" --restart unless-stopped --network kdfnet --ip "$ip" \
    -p 127.0.0.1:$port:7783 -v "$d:/kdf" -v "$K/bin/kdf:/usr/local/bin/kdf:ro" -w /kdf \
    -e MM_CONF_PATH=/kdf/MM2.json -e MM_COINS_PATH=/kdf/coins \
    ubuntu:24.04 bash -c "apt-get update -qq >/dev/null && apt-get install -y -qq ca-certificates >/dev/null; exec kdf" >/dev/null
  echo "kdf-$role started on 127.0.0.1:$port"
  port=$((port+1))
done
curl -fsSL "$BASE/kdf.sh" -o /usr/local/bin/kdf.sh && chmod 755 /usr/local/bin/kdf.sh
echo "Done. Wait ~30s, then: kdf.sh maker version"
