#!/usr/bin/env bash
# XCL node for the pool: binaries from $1 (extracted release dir), systemd service, pool wallet.
set -euo pipefail
BIN="$1"
install -m 755 "$BIN"/bin/projectxcld "$BIN"/bin/projectxcl-cli "$BIN"/bin/projectxcl-tx /usr/local/bin/
mkdir -p /root/.projectxcl /root/pool-secrets && chmod 700 /root/pool-secrets
[ -f /root/pool-secrets/rpc.pass ] || openssl rand -hex 24 > /root/pool-secrets/rpc.pass
cat > /root/.projectxcl/projectxcl.conf <<CONF
server=1
listen=1
port=9888
rpcport=9332
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
rpcuser=pool
rpcpassword=$(cat /root/pool-secrets/rpc.pass)
addnode=143.198.113.12
addnode=165.227.91.143
dbcache=100
maxconnections=64
CONF
chmod 600 /root/.projectxcl/projectxcl.conf
cat > /etc/systemd/system/projectxcld.service <<UNIT
[Unit]
Description=XCL Core node
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/usr/local/bin/projectxcld -printtoconsole=0
ExecStop=/usr/local/bin/projectxcl-cli stop
Restart=on-failure
RestartSec=10
TimeoutStopSec=120
User=root

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now projectxcld
sleep 15
# legacy (BDB) wallet, loaded automatically on every start
[ -d /root/.projectxcl/wallets/pool ] || projectxcl-cli createwallet pool false false "" false false true >/dev/null
projectxcl-cli getnetworkinfo | grep subversion
projectxcl-cli listwallets
[ -f /root/pool-secrets/pool.address ] || projectxcl-cli -rpcwallet=pool getnewaddress "pool" legacy > /root/pool-secrets/pool.address
echo "pool address: $(cat /root/pool-secrets/pool.address)"
projectxcl-cli getblockcount
echo NODE-DONE
