#!/bin/bash
# Read-only DEX observer for the XCL market box. Holds no funds.
# Joins the public Gleec/Komodo DEX network (netid 6133) via the official seed nodes,
# keeps XCL and LTC enabled so their order books are tracked, and (as a seed) records
# network swap stats in its own MM2.db for market.py.
set -euo pipefail
D=/opt/kdf/market
mkdir -p $D/db
curl -fsS https://raw.githubusercontent.com/GLEECBTC/coins/master/coins -o /opt/kdf/coins-gleec.new
python3 -c "import json;c=json.load(open('/opt/kdf/coins-gleec.new'));assert any(x['coin']=='XCL-segwit' for x in c)"
mv /opt/kdf/coins-gleec.new /opt/kdf/coins-gleec
if [ ! -f $D/MM2.json ]; then
python3 - <<'PY'
import json, secrets, string
def pw():
    a = string.ascii_letters + string.digits
    while True:
        p = ''.join(secrets.choice(a) for _ in range(28)) + 'Aa1-'
        if not any(p[i] == p[i+1] == p[i+2] for i in range(len(p) - 2)):
            return p
cfg = {
    "gui": "xcl-market-observer", "netid": 6133, "i_am_seed": True,
    "seednodes": ["seed01.cipig.net", "seed02.cipig.net", "kdfseed1.decker.im",
                  "staking1.gleec.com", "staking2.gleec.com", "seed01.swapscope.net"],
    "passphrase": ' '.join(secrets.token_hex(4) for _ in range(12)),  # throwaway, never funded
    "rpc_password": pw(), "rpcip": "127.0.0.1", "rpcport": 7783, "dbdir": "/kdf/db",
}
json.dump(cfg, open('/opt/kdf/market/MM2.json', 'w'), indent=1)
PY
chmod 600 $D/MM2.json
fi
cp /opt/kdf/coins-gleec $D/coins
docker rm -f kdf-market >/dev/null 2>&1 || true
docker run -d --name kdf-market --restart unless-stopped --network kdfnet --ip 172.31.77.4 \
  -v "$D:/kdf" -v /opt/kdf/bin/kdf:/usr/local/bin/kdf:ro -w /kdf \
  -e MM_CONF_PATH=/kdf/MM2.json -e MM_COINS_PATH=/kdf/coins \
  ubuntu:24.04 bash -c "apt-get update -qq >/dev/null && apt-get install -y -qq ca-certificates curl >/dev/null; exec kdf" >/dev/null
echo "kdf-market started (query with: kdf.sh market <method> [json])"
