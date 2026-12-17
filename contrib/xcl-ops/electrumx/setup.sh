#!/bin/bash
# Set up an ElectrumX server for XCL on a droplet that already runs an XCL node.
# Usage: bash setup.sh <commit> <hostname> [node.conf] [notls]
#   notls = start syncing with plain TCP only (before DNS/certificates are ready); rerun without it later.
#   e.g. bash setup.sh abc1234 electrum1.projectxcl.com /root/.projectxcl/projectxcl.conf
# - Builds the ElectrumX image with the XCL coin definition (Docker).
# - Reads the node's RPC login from its .conf (never printed) into /etc/electrumx/xcl.env (chmod 600).
# - Gets a Let's Encrypt certificate for <hostname> (nginx plugin, or standalone if no nginx).
# - Runs the container on the host network: TCP 50001, SSL 50002, WSS 50004, admin RPC 127.0.0.1:8001.
# - Opens 50001/50002/50004 in ufw if ufw is active.
set -euo pipefail
C="${1:?commit}"; HOST="${2:?hostname}"; CONF="${3:-/root/.projectxcl/projectxcl.conf}"; MODE="${4:-tls}"
BASE="https://raw.githubusercontent.com/projectxcel/projectxcl/$C/contrib/xcl-ops/electrumx"
[ -f "$CONF" ] || { echo "node config not found: $CONF"; exit 1; }
command -v docker >/dev/null || { echo "docker is required"; exit 1; }

BUILD=/opt/electrumx-xcl; mkdir -p "$BUILD" /etc/electrumx/certs /var/lib/electrumx-xcl
for f in Dockerfile xcl_coin.py patch_coins.py; do curl -fsSL "$BASE/$f" -o "$BUILD/$f"; done
docker build -q -t electrumx-xcl:latest "$BUILD"

# Node RPC login -> env file (values never echoed)
python3 - "$CONF" "$HOST" "$MODE" > /etc/electrumx/xcl.env <<'PY'
import sys, urllib.parse
conf, host, mode = sys.argv[1], sys.argv[2], sys.argv[3]
kv = {}
for line in open(conf):
    line = line.strip()
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1); kv.setdefault(k.strip(), v.strip())
user, pw = kv.get("rpcuser"), kv.get("rpcpassword")
if not user or not pw:
    sys.exit("rpcuser/rpcpassword not found in " + conf)
port = kv.get("rpcport", "9332")
q = lambda s: urllib.parse.quote(s, safe="")
print(f"DAEMON_URL=http://{q(user)}:{q(pw)}@127.0.0.1:{port}/")
print("COIN=ProjectExcelsior\nNET=mainnet\nDB_ENGINE=leveldb\nDB_DIRECTORY=/data\nCACHE_MB=256")
if mode == "notls":
    print("SERVICES=tcp://:50001,rpc://127.0.0.1:8001")
    print(f"REPORT_SERVICES=tcp://{host}:50001")
else:
    print("SERVICES=tcp://:50001,ssl://:50002,wss://:50004,rpc://127.0.0.1:8001")
    print(f"REPORT_SERVICES=tcp://{host}:50001,ssl://{host}:50002,wss://{host}:50004")
    print("SSL_CERTFILE=/certs/fullchain.pem\nSSL_KEYFILE=/certs/privkey.pem")
print("PEER_DISCOVERY=self\nPEER_ANNOUNCE=")
PY
chmod 600 /etc/electrumx/xcl.env

# TLS certificate
if [ "$MODE" != "notls" ]; then
if [ ! -f "/etc/letsencrypt/live/$HOST/fullchain.pem" ]; then
  if systemctl is-active --quiet nginx; then
    certbot certonly --nginx -d "$HOST" --non-interactive --agree-tos --register-unsafely-without-email
  else
    certbot certonly --standalone -d "$HOST" --non-interactive --agree-tos --register-unsafely-without-email
  fi
fi
cat > /etc/letsencrypt/renewal-hooks/deploy/electrumx-xcl.sh <<HOOK
#!/bin/sh
cp -L /etc/letsencrypt/live/$HOST/fullchain.pem /etc/letsencrypt/live/$HOST/privkey.pem /etc/electrumx/certs/
chown 1000:1000 /etc/electrumx/certs/*.pem
docker restart electrumx-xcl >/dev/null 2>&1 || true
HOOK
chmod 755 /etc/letsencrypt/renewal-hooks/deploy/electrumx-xcl.sh
cp -L "/etc/letsencrypt/live/$HOST/fullchain.pem" "/etc/letsencrypt/live/$HOST/privkey.pem" /etc/electrumx/certs/
chmod 600 /etc/electrumx/certs/privkey.pem
chown 1000:1000 /etc/electrumx/certs/*.pem
fi
chown -R 1000:1000 /var/lib/electrumx-xcl

# Firewall
if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  for p in 50001 50002 50004; do ufw allow "$p/tcp" >/dev/null; done
fi

docker rm -f electrumx-xcl >/dev/null 2>&1 || true
docker run -d --name electrumx-xcl --restart unless-stopped --network host \
  --env-file /etc/electrumx/xcl.env \
  -v /var/lib/electrumx-xcl:/data -v /etc/electrumx/certs:/certs:ro \
  --log-opt max-size=20m --log-opt max-file=3 \
  electrumx-xcl:latest
sleep 5
docker logs --tail 15 electrumx-xcl
echo "ElectrumX for $HOST started. Follow sync with: docker logs -f electrumx-xcl"
